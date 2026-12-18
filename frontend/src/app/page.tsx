import { Suspense } from "react";
import { Library } from "@/components/library";

export default function LibraryPage() {
  // useSearchParams needs a Suspense boundary in a static export.
  return (
    <Suspense>
      <Library />
    </Suspense>
  );
}
