"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { signOut, useSession } from "@/lib/session";

export function SiteHeader() {
  const session = useSession();
  const router = useRouter();

  async function leave() {
    // Signed out locally even if the request fails, so the page always moves on.
    await signOut().catch(() => undefined);
    router.replace("/login/");
  }

  return (
    <header className="border-b border-line bg-white">
      <div className="flex flex-wrap items-center gap-x-8 gap-y-2 px-6 py-3">
        <span className="font-semibold">Viko Coding Practice</span>
        {session && (
          <>
            <nav aria-label="Main" className="flex gap-6">
              <Link href="/" className="text-accent hover:underline">
                Problems
              </Link>
              <Link href="/course/" className="text-accent hover:underline">
                Course
              </Link>
              <Link href="/submissions/" className="text-accent hover:underline">
                Submissions
              </Link>
            </nav>
            <div className="ml-auto flex items-center gap-4 text-sm">
              <span className="text-muted">{session.email}</span>
              <button type="button" onClick={leave} className="text-accent hover:underline">
                Sign out
              </button>
            </div>
          </>
        )}
      </div>
    </header>
  );
}
