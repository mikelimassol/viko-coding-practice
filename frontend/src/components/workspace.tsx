"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useEffectEvent, useState, useSyncExternalStore, type KeyboardEvent, type ReactNode } from "react";
import { api, ApiError } from "@/lib/api";
import { DraftSaver } from "@/lib/autosave";
import { callText, python } from "@/lib/format";
import { DIFFICULTIES, VERDICTS } from "@/lib/labels";
import type { AttemptDetail, ExerciseDetail, Kind, RunnerStatus } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { AttemptsTab } from "./attempts-tab";
import { CodeEditor } from "./code-editor";
import { CompareDialog } from "./compare-dialog";
import { Description } from "./description";
import { ReplaceCodeDialog } from "./replace-code-dialog";
import { Output, passedText, Results, ScriptOutput } from "./results";
import { SolutionDialog } from "./solution-dialog";
import { Button, ErrorMessage, StatusBadge } from "./ui";

/** The page for the exercise named by ?slug=. */
export function Workspace() {
  const slug = useSearchParams().get("slug");
  const { data, error } = useApi<ExerciseDetail>(slug ? `/api/exercises/${encodeURIComponent(slug)}` : null);

  if (!slug || error?.status === 404) {
    return (
      <>
        <h1 className="text-2xl font-semibold">No such problem</h1>
        <p className="mt-2">
          <Link href="/" className="text-accent underline">
            Go to problems
          </Link>
        </p>
      </>
    );
  }
  if (error) return <ErrorMessage>{error.message}</ErrorMessage>;
  if (!data) return <p className="text-muted">Loading problem…</p>;
  // Another exercise gets a new workspace, so no state can leak between them.
  return <LoadedWorkspace key={data.slug} exercise={data} />;
}

/** `code` is the code of the attempt to load or compare. */
type OpenDialog = { name: "reset" | "solution" } | { name: "load" | "compare"; code: string };

function LoadedWorkspace({ exercise }: { exercise: ExerciseDetail }) {
  const { slug, starter } = exercise;
  const initial = exercise.draft ?? starter;
  const [code, setCode] = useState(initial);
  const [saver] = useState(() => new DraftSaver(slug, initial));
  const [judging, setJudging] = useState<Kind | null>(null);
  const [result, setResult] = useState<AttemptDetail | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [attempts, setAttempts] = useState(0);
  const [status, setStatus] = useState(exercise.status);
  const [dialog, setDialog] = useState<OpenDialog | null>(null);
  const { data: runner, reload: reloadRunner } = useApi<RunnerStatus>("/api/runner/status");
  // An unknown status leaves the buttons on: a run then reports the problem itself.
  const runnerDown = runner?.available === false;

  useEffect(() => {
    const flush = () => saver.flush();
    const onVisibility = () => (document.hidden ? flush() : reloadRunner());
    window.addEventListener("pagehide", flush);
    document.addEventListener("visibilitychange", onVisibility);
    return () => {
      window.removeEventListener("pagehide", flush);
      document.removeEventListener("visibilitychange", onVisibility);
      flush();
    };
  }, [saver, reloadRunner]);

  function edit(next: string) {
    setCode(next);
    saver.edit(next);
  }

  function replace(next: string) {
    edit(next);
    void saver.save();
  }

  async function judge(kind: Kind) {
    if (judging || runnerDown) return;
    setJudging(kind);
    setFailure(null);
    try {
      const attempt = await saver.judge((current) =>
        api<AttemptDetail>(`/api/exercises/${slug}/${kind}`, { method: "POST", json: { code: current } }),
      );
      setResult(attempt);
      setAttempts((count) => count + 1);
      setStatus((before) =>
        before === "solved" || (kind === "submit" && attempt.verdict === "accepted") ? "solved" : "attempted",
      );
    } catch (error) {
      setFailure(error instanceof ApiError ? error.message : "Something went wrong. Try again.");
      if (error instanceof ApiError && error.status === 503) reloadRunner();
    } finally {
      setJudging(null);
    }
  }

  // Captured on the window, so the shortcuts work anywhere on the page and the editor
  // does not also insert a line.
  const onShortcut = useEffectEvent((event: globalThis.KeyboardEvent) => {
    if (event.key !== "Enter" || !(event.metaKey || event.ctrlKey) || dialog) return;
    event.preventDefault();
    event.stopPropagation();
    if (!event.repeat) void judge(event.shiftKey ? "submit" : "run");
  });
  useEffect(() => {
    const listener = (event: globalThis.KeyboardEvent) => onShortcut(event);
    window.addEventListener("keydown", listener, { capture: true });
    return () => window.removeEventListener("keydown", listener, { capture: true });
  }, []);

  const blocked = judging !== null || runnerDown;
  return (
    <div data-wide className="flex flex-col gap-4 lg:h-[calc(100dvh-5.5rem)]">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <h1 className="text-xl font-semibold">{exercise.title}</h1>
        <span className="text-sm text-muted">{DIFFICULTIES[exercise.difficulty]}</span>
        <StatusBadge status={status} />
      </div>
      <div className="grid min-h-0 flex-1 gap-4 lg:grid-cols-2">
        <Tabs
          tabs={[
            { name: "Description", content: <Description exercise={exercise} /> },
            {
              name: "Attempts",
              content: (
                <AttemptsTab
                  slug={slug}
                  version={attempts}
                  onLoad={(attempt) => setDialog({ name: "load", code: attempt })}
                  onCompare={(attempt) => setDialog({ name: "compare", code: attempt })}
                />
              ),
            },
          ]}
        />
        <div className="flex min-h-0 min-w-0 flex-col gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <Button onClick={() => setDialog({ name: "reset" })} disabled={code === starter}>
              Reset
            </Button>
            <Button onClick={() => setDialog({ name: "solution" })}>Show solution</Button>
            <SaveIndicator saver={saver} />
            <div className="ml-auto flex gap-2">
              <Button
                onClick={() => judge("run")}
                disabled={blocked}
                title="Ctrl or Cmd + Enter"
                aria-keyshortcuts="Control+Enter Meta+Enter"
              >
                {judging === "run" ? "Running…" : "Run"}
              </Button>
              <Button
                variant="primary"
                onClick={() => judge("submit")}
                disabled={blocked}
                title="Ctrl or Cmd + Shift + Enter"
                aria-keyshortcuts="Control+Shift+Enter Meta+Shift+Enter"
              >
                {judging === "submit" ? "Submitting…" : "Submit"}
              </Button>
            </div>
          </div>
          {runnerDown && (
            <div role="status" className="flex items-center gap-3 rounded-md bg-warn-soft px-3 py-2 text-sm text-warn">
              <p>
                {`Code runner unavailable: ${runner?.reason}. Start Docker and run scripts/start-mac.sh (it builds the runner image).`}
              </p>
              <Button onClick={reloadRunner}>Check again</Button>
            </div>
          )}
          <div className="h-96 shrink-0 overflow-hidden rounded-md border border-line bg-white lg:h-auto lg:min-h-0 lg:flex-3 lg:shrink">
            <CodeEditor value={code} onChange={edit} />
          </div>
          {/* Always on the page, because a live region that arrives with its text is often not announced. */}
          <p role="status" data-testid="verdict" className="sr-only">
            {result && !judging && `${VERDICTS[result.verdict]}, ${passedText(result)}`}
          </p>
          <section aria-label="Results" aria-busy={judging !== null} className="space-y-3 lg:min-h-0 lg:flex-2 lg:overflow-y-auto">
            {/* The banner above already says the same when the runner is down. */}
            {failure && !runnerDown && <ErrorMessage>{failure}</ErrorMessage>}
            {result ? <Results key={result.id} attempt={result} /> : <SampleCases exercise={exercise} />}
          </section>
        </div>
      </div>
      {dialog?.name === "solution" && <SolutionDialog slug={slug} onClose={() => setDialog(null)} />}
      {dialog?.name === "reset" && (
        <ReplaceCodeDialog
          title="Start over?"
          message="This replaces your code with the starter code."
          onReplace={() => replace(starter)}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.name === "load" && (
        <ReplaceCodeDialog
          title="Load this attempt?"
          message="This replaces the code in the editor with the code of this attempt."
          onReplace={() => replace(dialog.code)}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.name === "compare" && (
        <CompareDialog attempt={dialog.code} current={code} onClose={() => setDialog(null)} />
      )}
    </div>
  );
}

/** What Run will check, shown until there is a result. */
function SampleCases({ exercise }: { exercise: ExerciseDetail }) {
  return exercise.samples.map((sample, index) => (
    <div key={index} className="rounded-md border border-line bg-white p-3">
      <h2 className="text-sm font-semibold">Sample {index + 1}</h2>
      <dl className="mt-2 space-y-2">
        {"script" in sample ? (
          <ScriptOutput steps={sample.script} />
        ) : (
          <>
            <Output label="Call" text={callText(sample.function ?? exercise.entrypoint, sample.args)} />
            <Output label="Expected" text={python(sample.expected)} />
          </>
        )}
      </dl>
    </div>
  ));
}

function SaveIndicator({ saver }: { saver: DraftSaver }) {
  const status = useSyncExternalStore(saver.subscribe, saver.getStatus, saver.getStatus);
  return (
    <div className="flex items-center gap-2 text-sm text-muted">
      <span role="status" className={status === "failed" ? "font-semibold text-error" : undefined}>
        {{ saved: "Saved", saving: "Saving…", failed: "Not saved" }[status]}
      </span>
      {status === "failed" && <Button onClick={() => saver.save()}>Save now</Button>}
    </div>
  );
}

function Tabs({ tabs }: { tabs: { name: string; content: ReactNode }[] }) {
  const [selected, setSelected] = useState(0);

  function onKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    const next = (selected + step + tabs.length) % tabs.length;
    setSelected(next);
    event.currentTarget.querySelectorAll<HTMLElement>("[role=tab]")[next].focus();
  }

  return (
    <div className="flex min-h-0 min-w-0 flex-col rounded-md border border-line bg-white">
      <div role="tablist" aria-label="Problem" onKeyDown={onKeyDown} className="flex border-b border-line">
        {tabs.map(({ name }, index) => (
          <button
            key={name}
            type="button"
            role="tab"
            id={`tab-${name}`}
            aria-selected={index === selected}
            aria-controls="tab-panel"
            tabIndex={index === selected ? 0 : -1}
            onClick={() => setSelected(index)}
            className="-mb-px border-b-2 border-transparent px-4 py-2.5 text-sm font-semibold text-muted aria-selected:border-accent aria-selected:text-ink"
          >
            {name}
          </button>
        ))}
      </div>
      <div
        role="tabpanel"
        id="tab-panel"
        aria-labelledby={`tab-${tabs[selected].name}`}
        tabIndex={0}
        className="min-h-0 flex-1 overflow-y-auto p-5"
      >
        {tabs[selected].content}
      </div>
    </div>
  );
}
