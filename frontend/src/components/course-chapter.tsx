"use client";

import Link from "next/link";
import { useId, useState } from "react";
import { DIFFICULTIES } from "@/lib/labels";
import type { CourseChapter } from "@/lib/types";
import { Prose } from "./prose";
import { Button, StatusBadge } from "./ui";

/** One pattern: its progress, its lesson (shown on request) and its exercises, easy to hard. */
export function CourseChapterSection({ chapter, number }: { chapter: CourseChapter; number: number }) {
  const [reading, setReading] = useState(false);
  const lessonId = useId();
  const total = chapter.exercises.length;
  const headingId = `chapter-${chapter.pattern}`;

  return (
    <section aria-labelledby={headingId} className="rounded-md border border-line bg-white p-4">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <h2 id={headingId} className="text-lg font-semibold">
          {number}. {chapter.title}
        </h2>
        <span className="text-sm text-muted">
          {chapter.solved} of {total} solved
        </span>
        <progress
          value={chapter.solved}
          max={total}
          aria-label={`${chapter.title} progress`}
          className="h-2 w-32 accent-accent"
        />
        <div className="sm:ml-auto">
          <Button aria-expanded={reading} aria-controls={lessonId} onClick={() => setReading(!reading)}>
            {reading ? "Hide the lesson" : "Read the lesson"}
          </Button>
        </div>
      </div>
      {reading && (
        <div id={lessonId} className="mt-4 border-t border-line pt-4">
          <Prose>{chapter.lesson}</Prose>
        </div>
      )}
      <ol className="mt-3 divide-y divide-line">
        {chapter.exercises.map((exercise) => (
          <li key={exercise.slug} className="flex flex-wrap items-center gap-x-4 gap-y-1 py-2">
            <Link href={`/problem/?slug=${exercise.slug}`} className="text-accent underline">
              {exercise.title}
            </Link>
            <span className="text-sm text-muted">{DIFFICULTIES[exercise.difficulty]}</span>
            <span className="ml-auto">
              <StatusBadge status={exercise.status} />
            </span>
          </li>
        ))}
      </ol>
    </section>
  );
}
