"use client";

import { useEffect, useRef } from "react";
import type { TutorMessage } from "@/lib/types";
import { Prose } from "./prose";

type Props = { messages: TutorMessage[]; pending: string | null };

/** The conversation, oldest first. The tutor writes Markdown; the user's own text is shown as typed. */
export function TutorMessages({ messages, pending }: Props) {
  const end = useRef<HTMLDivElement>(null);
  const count = messages.length;

  useEffect(() => {
    end.current?.scrollIntoView?.({ block: "end" });
  }, [count, pending]);

  if (count === 0 && pending === null) {
    return (
      <p className="text-sm text-muted">
        Ask for a hint, a review of your code or a mock interview. The tutor sees the problem, your code and your last
        sample results, never the hidden tests.
      </p>
    );
  }
  return (
    <ol aria-label="Conversation" className="space-y-3">
      {messages.map((message) => (
        <li key={message.id}>
          <Bubble role={message.role} content={message.content} />
        </li>
      ))}
      {pending !== null && (
        <li>
          <Bubble role="user" content={pending} />
          <p role="status" className="mt-3 text-sm text-muted">
            The tutor is thinking…
          </p>
        </li>
      )}
      <div ref={end} />
    </ol>
  );
}

function Bubble({ role, content }: { role: TutorMessage["role"]; content: string }) {
  if (role === "user") {
    return (
      <div className="ml-6 rounded-md bg-accent-soft px-3 py-2 text-sm whitespace-pre-wrap [overflow-wrap:anywhere]">
        <span className="sr-only">You: </span>
        {content}
      </div>
    );
  }
  return (
    <div className="rounded-md border border-line px-3 py-2 text-sm">
      <span className="sr-only">Tutor: </span>
      <Prose>{content}</Prose>
    </div>
  );
}
