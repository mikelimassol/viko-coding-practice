"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useEffectEvent, useState, useSyncExternalStore } from "react";
import { api, ApiError } from "@/lib/api";
import { DraftSaver } from "@/lib/autosave";
import { callText, clockTime, python } from "@/lib/format";
import { DIFFICULTIES, VERDICTS } from "@/lib/labels";
import type { AttemptDetail, ExerciseDetail, Kind, RunnerStatus, TutorStatus } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { useTimedTest } from "@/lib/use-timed-test";
import { useTutorOpen } from "@/lib/use-tutor-open";
import { AttemptsTab } from "./attempts-tab";
import { CodeEditor } from "./code-editor";
import { CompareDialog } from "./compare-dialog";
import { Countdown } from "./countdown";
import { Description } from "./description";
import { GetHelpDialog, TimeUpDialog } from "./end-test-dialogs";
import { ReplaceCodeDialog } from "./replace-code-dialog";
import { Output, passedText, Results, ScriptOutput } from "./results";
import { SolutionDialog } from "./solution-dialog";
import { StartTestDialog } from "./start-test-dialog";
import { Tabs } from "./tabs";
import { TutorButton, TutorOffDialog } from "./tutor-button";
import { TutorDrawer } from "./tutor-drawer";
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
type OpenDialog = { name: "reset" | "solution" | "start" | "help" | "tutor-off" } | { name: "load" | "compare"; code: string };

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
  const [bestTime, setBestTime] = useState(exercise.bestTimeSeconds);
  const [solvedIn, setSolvedIn] = useState<number | null>(null);
  const { test, reload: reloadTest, start, end, clear } = useTimedTest();
  // A test of another problem only shows a link to it; a test of this one hides the help.
  const testing = test?.slug === slug;
  // A submit sent in time still counts, so its answer comes before the news that time is up.
  const timeUp = testing && test.over && !judging;
  const { data: runner, reload: reloadRunner } = useApi<RunnerStatus>("/api/runner/status");
  // An unknown status leaves the buttons on: a run then reports the problem itself.
  const runnerDown = runner?.available === false;
  // Read once per page, so a change to .env shows after a restart and a reload.
  const { data: tutor } = useApi<TutorStatus>("/api/tutor/status");
  const [tutorOpen, setTutorOpen] = useTutorOpen();
  // The tutor is help, so a timed test hides it like Show solution.
  const showTutor = tutor?.enabled === true && tutorOpen && test !== undefined && !testing;

  useEffect(() => {
    const flush = () => saver.flush();
    const onVisibility = () => {
      if (document.hidden) return flush();
      reloadRunner();
      // Another tab may have ended or started a test, and a sleeping laptop stops the timer.
      reloadTest();
    };
    window.addEventListener("pagehide", flush);
    document.addEventListener("visibilitychange", onVisibility);
    return () => {
      window.removeEventListener("pagehide", flush);
      document.removeEventListener("visibilitychange", onVisibility);
      flush();
    };
  }, [saver, reloadRunner, reloadTest]);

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
    setSolvedIn(null);
    try {
      const attempt = await saver.judge((current) =>
        api<AttemptDetail>(`/api/exercises/${slug}/${kind}`, { method: "POST", json: { code: current } }),
      );
      setResult(attempt);
      setAttempts((count) => count + 1);
      const seconds = attempt.timedSeconds;
      if (seconds !== null) {
        clear();
        setSolvedIn(seconds);
        setBestTime((before) => Math.min(before ?? seconds, seconds));
      }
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
    if (event.key !== "Enter" || !(event.metaKey || event.ctrlKey) || dialog || timeUp) return;
    // A dialog of the tutor's own, or typing to it, is not the editor.
    if (document.querySelector("dialog[open]") || (event.target as Element | null)?.closest?.("[data-tutor]")) return;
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
        {bestTime !== null && <span className="text-sm text-muted">Best time {clockTime(bestTime)}</span>}
        {testing && !test.over && (
          <div className="flex items-center gap-3 sm:ml-auto">
            <Countdown deadline={test.deadline} />
            <Button onClick={() => setDialog({ name: "help" })} disabled={judging !== null}>
              Get help
            </Button>
          </div>
        )}
        {test && !testing && !test.over && (
          <p className="text-sm text-muted sm:ml-auto">
            A timed test is running:{" "}
            <Link href={`/problem/?slug=${test.slug}`} className="text-accent underline">
              {test.title}
            </Link>
          </p>
        )}
      </div>
      <div
        className={`grid min-h-0 flex-1 gap-4 ${showTutor ? "lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)_minmax(20rem,26rem)]" : "lg:grid-cols-2"}`}
      >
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
            {/* Hidden until it is known whether a test is running. */}
            {test !== undefined && !testing && (
              <>
                <Button onClick={() => setDialog({ name: "solution" })}>Show solution</Button>
                {tutor && (
                  <TutorButton
                    enabled={tutor.enabled}
                    open={tutorOpen}
                    onClick={() => (tutor.enabled ? setTutorOpen(!tutorOpen) : setDialog({ name: "tutor-off" }))}
                  />
                )}
                {(test === null || test.over) && (
                  <Button onClick={() => setDialog({ name: "start" })} disabled={judging !== null}>
                    Start timed test
                  </Button>
                )}
              </>
            )}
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
          {solvedIn !== null && (
            <p role="status" className="rounded-md bg-accent-soft px-3 py-2 text-sm font-semibold text-accent">
              Timed test solved in {clockTime(solvedIn)}.
            </p>
          )}
          <section aria-label="Results" aria-busy={judging !== null} className="space-y-3 lg:min-h-0 lg:flex-2 lg:overflow-y-auto">
            {/* The banner above already says the same when the runner is down. */}
            {failure && !runnerDown && <ErrorMessage>{failure}</ErrorMessage>}
            {result ? <Results key={result.id} attempt={result} /> : <SampleCases exercise={exercise} />}
          </section>
        </div>
        {showTutor && <TutorDrawer slug={slug} code={() => code} onClose={() => setTutorOpen(false)} />}
      </div>
      {dialog?.name === "tutor-off" && <TutorOffDialog onClose={() => setDialog(null)} />}
      {dialog?.name === "solution" && <SolutionDialog slug={slug} onClose={() => setDialog(null)} />}
      {dialog?.name === "start" && (
        <StartTestDialog
          difficulty={exercise.difficulty}
          replacesCode={code !== starter}
          onStart={async (minutes) => {
            await start(slug, minutes);
            replace(starter);
            setResult(null);
            setSolvedIn(null);
          }}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.name === "help" && !timeUp && <GetHelpDialog onEnd={end} onClose={() => setDialog(null)} />}
      {timeUp && (
        <TimeUpDialog
          onClose={() => {
            clear();
            setDialog(null);
          }}
        />
      )}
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
