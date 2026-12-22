"use client";

import { useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { TutorAction, TutorMessage } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { Dialog, DialogActions } from "./dialog";
import { TutorChatBox } from "./tutor-chat-box";
import { TutorMessages } from "./tutor-messages";
import { Button, ErrorMessage } from "./ui";

type Page = { items: TutorMessage[] };
type Props = { slug: string; code: () => string; onClose: () => void };

// What the conversation shows while an answer is on its way; the server saves the same words.
const BUTTON_MESSAGES: Record<Exclude<TutorAction, "chat">, string> = {
  hint: "Give me a hint.",
  review: "Review my attempt.",
  mock: "Start a mock interview.",
  solution: "Show me a full solution.",
};

const failureText = (error: unknown) => (error instanceof ApiError ? error.message : "Something went wrong. Try again.");

/** The tutor's chat, beside the editor. Each request carries the code as it is now. */
export function TutorDrawer({ slug, code, onClose }: Props) {
  const path = `/api/exercises/${slug}/tutor/messages`;
  const { data, error } = useApi<Page>(path);
  // Messages added since the conversation was loaded, or all of them after New conversation.
  const [added, setAdded] = useState<TutorMessage[]>([]);
  const [cleared, setCleared] = useState(false);
  const [pending, setPending] = useState<string | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [confirming, setConfirming] = useState(false);
  const messages = [...(cleared ? [] : (data?.items ?? [])), ...added];
  const busy = pending !== null || !data;

  async function ask(action: TutorAction, message?: string): Promise<boolean> {
    if (busy) return false;
    setPending(message ?? BUTTON_MESSAGES[action as Exclude<TutorAction, "chat">]);
    setFailure(null);
    try {
      const answer = await api<Page>(`/api/exercises/${slug}/tutor`, {
        method: "POST",
        json: { action, code: code(), message },
      });
      setAdded((before) => [...before, ...answer.items]);
      return true;
    } catch (failed) {
      setFailure(failureText(failed));
      return false;
    } finally {
      setPending(null);
    }
  }

  async function clear() {
    if (busy) return;
    setFailure(null);
    try {
      await api(path, { method: "DELETE" });
      setCleared(true);
      setAdded([]);
    } catch (failed) {
      setFailure(failureText(failed));
    }
  }

  return (
    <aside
      id="tutor-drawer"
      aria-label="AI tutor"
      data-tutor
      className="flex h-[calc(100dvh-18rem)] min-h-80 min-w-0 flex-col rounded-xl border border-line bg-surface shadow-xs lg:h-auto lg:min-h-0 lg:flex-1"
    >
      <div className="flex items-center justify-between gap-2 border-b border-line px-3 py-2">
        <h2 className="font-semibold">AI tutor</h2>
        <div className="flex gap-2">
          <Button onClick={clear} disabled={busy || messages.length === 0}>
            New conversation
          </Button>
          <Button onClick={onClose}>Close</Button>
        </div>
      </div>
      <div className="flex flex-wrap gap-2 border-b border-line px-3 py-2">
        <Button onClick={() => ask("hint")} disabled={busy}>
          Hint
        </Button>
        <Button onClick={() => ask("review")} disabled={busy}>
          Review
        </Button>
        <Button onClick={() => ask("mock")} disabled={busy}>
          Mock interview
        </Button>
        <Button onClick={() => setConfirming(true)} disabled={busy}>
          Ask AI for a full solution
        </Button>
      </div>
      <div aria-busy={busy} className="min-h-0 flex-1 space-y-3 overflow-y-auto p-3">
        {error ? (
          <ErrorMessage>{error.message}</ErrorMessage>
        ) : data ? (
          <TutorMessages messages={messages} pending={pending} />
        ) : (
          <p className="text-sm text-muted">Loading the conversation…</p>
        )}
        {failure && <ErrorMessage>{failure}</ErrorMessage>}
      </div>
      <TutorChatBox busy={busy} onSend={(message) => ask("chat", message)} />
      {confirming && (
        <Dialog title="Ask for a full solution?" onClose={() => setConfirming(false)}>
          <p className="mt-2">
            The tutor writes a complete answer of its own, building on your code. Your code stays as it is. To see the
            stored reference solution instead, use Show solution.
          </p>
          <DialogActions>
            <Button onClick={() => setConfirming(false)}>Cancel</Button>
            <Button
              variant="primary"
              onClick={() => {
                setConfirming(false);
                void ask("solution");
              }}
            >
              Ask for a solution
            </Button>
          </DialogActions>
        </Dialog>
      )}
    </aside>
  );
}
