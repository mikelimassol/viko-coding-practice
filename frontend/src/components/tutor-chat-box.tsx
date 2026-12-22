"use client";

import { useState, type FormEvent, type KeyboardEvent } from "react";
import { Button } from "./ui";

export const MAX_MESSAGE_LENGTH = 4000;

/** Where the user writes to the tutor. Enter sends, Shift+Enter starts a new line. */
export function TutorChatBox({ busy, onSend }: { busy: boolean; onSend: (message: string) => Promise<boolean> }) {
  const [text, setText] = useState("");
  const message = text.trim();

  async function send(event?: FormEvent) {
    event?.preventDefault();
    if (busy || !message) return;
    if (await onSend(message)) setText("");
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key !== "Enter" || event.shiftKey || event.metaKey || event.ctrlKey || event.nativeEvent.isComposing) return;
    event.preventDefault();
    void send();
  }

  return (
    <form onSubmit={send} className="flex flex-col gap-2 border-t border-line p-3">
      <label className="sr-only" htmlFor="tutor-message">
        Message to the tutor
      </label>
      <textarea
        id="tutor-message"
        rows={3}
        maxLength={MAX_MESSAGE_LENGTH}
        value={text}
        onChange={(event) => setText(event.target.value)}
        onKeyDown={onKeyDown}
        placeholder="Ask a question"
        className="w-full resize-none rounded-lg border border-control bg-surface px-3 py-2 text-sm"
      />
      <div className="flex items-center justify-between gap-2 text-sm text-muted">
        <span>Enter sends, Shift+Enter adds a line</span>
        <Button type="submit" variant="primary" disabled={busy || !message}>
          Send
        </Button>
      </div>
    </form>
  );
}
