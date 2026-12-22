"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useEffectEvent, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { DraftSaver } from "@/lib/autosave";
import { clockTime } from "@/lib/format";
import { VERDICTS } from "@/lib/labels";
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
import { FoldMenu } from "./fold-menu";
import { ReplaceCodeDialog } from "./replace-code-dialog";
import { Resizable } from "./resizable";
import { passedText, Results } from "./results";
import { SampleCases } from "./sample-cases";
import { SaveIndicator } from "./save-indicator";
import { SolutionDialog } from "./solution-dialog";
import { StartTestDialog } from "./start-test-dialog";
import { Tabs } from "./tabs";
import { TutorButton, TutorOffDialog } from "./tutor-button";
import { TutorDrawer } from "./tutor-drawer";
import { Button, DifficultyLabel, ErrorMessage, StatusBadge } from "./ui";
import { ViewSwitcher, type View } from "./view-switcher";

/** The page for the exercise named by ?slug=. */
export function Workspace() {
  const slug = useSearchParams().get("slug");
  const { data, error } = useApi<ExerciseDetail>(slug ? `/api/exercises/${encodeURIComponent(slug)}` : null);

  if (!slug || error?.status === 404) {
    return (
      <>
        <h1 className="text-2xl font-semibold tracking-tight">No such problem</h1>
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
  const tutorOffered = tutor !== undefined && test !== undefined && !testing;
  const showTutor = tutor?.enabled === true && tutorOpen && tutorOffered;
  // What a narrow screen shows. Closing the tutor or starting a test takes its view away.
  const [view, setView] = useState<View>("problem");
  const shown = view === "tutor" && !showTutor ? "code" : view;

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
    setView("results");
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

  function openTutor() {
    if (!tutor?.enabled) return setDialog({ name: "tutor-off" });
    setTutorOpen(true);
    setView("tutor");
  }

  function closeTutor() {
    setTutorOpen(false);
    setView("code");
  }

  const blocked = judging !== null || runnerDown;
  const problem = (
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
  );
  const work = (
    <Resizable
      id="workspace-rows"
      direction="vertical"
      handleLabel="Resize the editor and the results"
      panes={[
        {
          id: "editor",
          size: "60%",
          min: 120,
          shown: shown === "code",
          content: (
            <div className="h-[calc(100dvh-18rem)] min-h-64 overflow-hidden rounded-xl border border-line bg-surface shadow-xs lg:h-auto lg:min-h-0 lg:flex-1">
              <CodeEditor value={code} onChange={edit} />
            </div>
          ),
        },
        {
          id: "results",
          min: 80,
          shown: shown === "results",
          content: (
            <section aria-label="Results" aria-busy={judging !== null} className="space-y-3 lg:min-h-0 lg:flex-1 lg:overflow-y-auto">
              {/* The banner above already says the same when the runner is down. */}
              {failure && !runnerDown && <ErrorMessage>{failure}</ErrorMessage>}
              {result ? <Results key={result.id} attempt={result} /> : <SampleCases exercise={exercise} />}
            </section>
          ),
        },
      ]}
    />
  );
  return (
    // The space at the bottom of a narrow screen is for the bar with Run and Submit.
    <div data-wide className="flex flex-col gap-3 pb-20 lg:h-[calc(100dvh-5.5rem)] lg:pb-0">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        <h1 className="text-xl font-semibold tracking-tight">{exercise.title}</h1>
        <DifficultyLabel difficulty={exercise.difficulty} />
        <StatusBadge status={status} />
        {bestTime !== null && <span className="text-sm text-muted">Best time {clockTime(bestTime)}</span>}
        {testing && !test.over && (
          <>
            <Countdown deadline={test.deadline} />
            <Button onClick={() => setDialog({ name: "help" })} disabled={judging !== null}>
              Get help
            </Button>
          </>
        )}
        {test && !testing && !test.over && (
          <p className="text-sm text-muted">
            A timed test is running:{" "}
            <Link href={`/problem/?slug=${test.slug}`} className="text-accent underline">
              {test.title}
            </Link>
          </p>
        )}
        <div className="ml-auto flex flex-wrap items-center gap-2">
          <SaveIndicator saver={saver} />
          <FoldMenu label="More" unfolds="lg">
            <Button onClick={() => setDialog({ name: "reset" })} disabled={code === starter}>
              Reset
            </Button>
            {/* Hidden until it is known whether a test is running. */}
            {test !== undefined && !testing && (
              <>
                <Button onClick={() => setDialog({ name: "solution" })}>Show solution</Button>
                {(test === null || test.over) && (
                  <Button onClick={() => setDialog({ name: "start" })} disabled={judging !== null}>
                    Start timed test
                  </Button>
                )}
              </>
            )}
          </FoldMenu>
          {tutorOffered && (
            // A narrow screen has the switcher below instead.
            <div className="max-lg:hidden">
              <TutorButton
                enabled={tutor.enabled}
                open={tutorOpen}
                onClick={() => (tutorOpen && tutor.enabled ? closeTutor() : openTutor())}
              />
            </div>
          )}
          <div className="flex gap-2 max-lg:fixed max-lg:inset-x-0 max-lg:bottom-0 max-lg:z-10 max-lg:border-t max-lg:border-line max-lg:bg-surface/90 max-lg:px-4 max-lg:pt-3 max-lg:pb-[calc(0.75rem+env(safe-area-inset-bottom))] max-lg:backdrop-blur-md max-lg:*:flex-1 max-lg:*:py-2.5">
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
      </div>
      <ViewSwitcher
        views={["problem", "code", "results", ...(tutorOffered ? (["tutor"] as const) : [])]}
        current={shown}
        tutorOff={tutor?.enabled === false}
        onChange={(next) => (next === "tutor" ? openTutor() : setView(next))}
      />
      {runnerDown && (
        <div role="status" className="flex items-center gap-3 rounded-lg bg-warn-soft px-3 py-2 text-sm text-warn">
          <p>
            {`Code runner unavailable: ${runner?.reason}. Start Docker and run scripts/start-mac.sh (it builds the runner image).`}
          </p>
          <Button onClick={reloadRunner}>Check again</Button>
        </div>
      )}
      {solvedIn !== null && (
        <p role="status" className="rounded-lg bg-good-soft px-3 py-2 text-sm font-semibold text-good">
          Timed test solved in {clockTime(solvedIn)}.
        </p>
      )}
      {/* Always on the page, because a live region that arrives with its text is often not announced. */}
      <p role="status" data-testid="verdict" className="sr-only">
        {result && !judging && `${VERDICTS[result.verdict]}, ${passedText(result)}`}
      </p>
      <div className="min-h-0 flex-1">
        <Resizable
          id="workspace-columns"
          direction="horizontal"
          handleLabel="Resize the columns"
          panes={[
            { id: "problem", size: "42%", min: 280, shown: shown === "problem", content: problem },
            { id: "work", min: 340, shown: shown === "code" || shown === "results", content: work },
            ...(showTutor
              ? [
                  {
                    id: "tutor",
                    size: "26%",
                    min: 300,
                    shown: shown === "tutor",
                    content: <TutorDrawer slug={slug} code={() => code} onClose={closeTutor} />,
                  },
                ]
              : []),
          ]}
        />
      </div>
      {dialog?.name === "tutor-off" && <TutorOffDialog onClose={() => setDialog(null)} />}
      {dialog?.name === "solution" && <SolutionDialog exercise={exercise} onClose={() => setDialog(null)} />}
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
          onReplace={() => {
            replace(dialog.code);
            setView("code");
          }}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.name === "compare" && (
        <CompareDialog attempt={dialog.code} current={code} onClose={() => setDialog(null)} />
      )}
    </div>
  );
}
