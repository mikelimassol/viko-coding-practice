"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { signOut, useSession } from "@/lib/session";
import { FoldMenu } from "./fold-menu";

const LINKS = [
  ["/", "Problems"],
  ["/course/", "Course"],
  ["/submissions/", "Submissions"],
];

export function SiteHeader() {
  const session = useSession();
  const router = useRouter();
  // With and without the trailing slash are the same page.
  const current = `${usePathname().replace(/\/$/, "")}/`;

  async function leave() {
    // Signed out locally even if the request fails, so the page always moves on.
    await signOut().catch(() => undefined);
    router.replace("/login/");
  }

  return (
    <header className="sticky top-0 z-20 h-14 border-b border-line bg-surface/80 backdrop-blur-md">
      <div className="flex h-full items-center justify-between gap-6 px-4 sm:px-6">
        <span className="flex items-center gap-2 font-semibold tracking-tight">
          <span aria-hidden className="grid size-7 place-items-center rounded-lg bg-accent font-mono text-sm text-on-accent">
            V
          </span>
          Viko Coding Practice
        </span>
        {session && (
          <FoldMenu label="Menu" unfolds="md">
            <nav aria-label="Main" className="flex flex-col gap-1 md:mr-auto md:flex-row">
              {LINKS.map(([href, name]) => (
                <Link
                  key={href}
                  href={href}
                  aria-current={current === href ? "page" : undefined}
                  className="rounded-lg px-3 py-1.5 text-sm font-medium text-muted transition hover:bg-accent-soft hover:text-ink aria-[current=page]:bg-accent-soft aria-[current=page]:text-accent"
                >
                  {name}
                </Link>
              ))}
            </nav>
            <span className="px-3 text-sm break-all text-muted md:truncate md:px-0">{session.email}</span>
            <button
              type="button"
              onClick={leave}
              className="rounded-lg px-3 py-1.5 text-left text-sm font-medium text-muted transition hover:bg-accent-soft hover:text-ink"
            >
              Sign out
            </button>
          </FoldMenu>
        )}
      </div>
    </header>
  );
}
