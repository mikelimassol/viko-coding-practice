import type { Metadata } from "next";
import { Suspense } from "react";
import { Submissions } from "@/components/submissions";

export const metadata: Metadata = { title: "Submissions · Viko Coding Practice" };

export default function SubmissionsPage() {
  // useSearchParams needs a Suspense boundary in a static export.
  return (
    <Suspense>
      <Submissions />
    </Suspense>
  );
}
