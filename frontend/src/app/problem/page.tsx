import type { Metadata } from "next";
import { Suspense } from "react";
import { Workspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Problem · Viko Coding Practice" };

export default function ProblemPage() {
  // useSearchParams needs a Suspense boundary in a static export.
  return (
    <Suspense>
      <Workspace />
    </Suspense>
  );
}
