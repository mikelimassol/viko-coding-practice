"use client";

import Link from "next/link";
import type { Course } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { CourseChapterSection } from "./course-chapter";
import { ErrorMessage } from "./ui";

/** The essentials course: a chapter per pattern, the progress through it, and a way to go on. */
export function CoursePage() {
  const { data, error } = useApi<Course>("/api/course");

  if (error) return <ErrorMessage>{error.message}</ErrorMessage>;
  if (!data) return <p className="text-muted">Loading the course…</p>;
  const total = data.chapters.reduce((sum, chapter) => sum + chapter.exercises.length, 0);
  const solved = data.chapters.reduce((sum, chapter) => sum + chapter.solved, 0);

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-2xl font-semibold tracking-tight">Essentials course</h1>
        <p className="text-muted">
          A path through the main patterns, from basic to advanced. Each chapter starts with a short lesson, then goes
          from easy to hard. Nothing is locked, and problems you solved before already count.
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-4 rounded-xl border border-line bg-surface shadow-xs px-4 py-3">
        <p className="font-semibold">
          {solved} of {total} solved
        </p>
        <progress value={solved} max={total || 1} aria-label="Course progress" className="h-1.5 w-48" />
        {data.next ? (
          <Link
            href={`/problem/?slug=${data.next.slug}`}
            className="rounded-lg border border-accent bg-accent px-3 py-1.5 text-sm font-medium text-on-accent transition hover:opacity-90 sm:ml-auto"
          >
            Continue: {data.next.title}
          </Link>
        ) : (
          total > 0 && <p className="text-good sm:ml-auto">You have solved every problem in the course.</p>
        )}
      </div>
      {data.chapters.map((chapter, index) => (
        <CourseChapterSection key={chapter.pattern} chapter={chapter} number={index + 1} />
      ))}
    </div>
  );
}
