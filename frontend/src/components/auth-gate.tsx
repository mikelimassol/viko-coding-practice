"use client";

import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { useSession } from "@/lib/session";
import { Redirect } from "./redirect";

/** Pages anyone may open; each sends a signed-in visitor on by itself. */
const PUBLIC_PATHS = new Set(["/login", "/signup"]);

/** Renders a page only for a signed-in user and sends everyone else to the login page. */
export function AuthGate({ children }: { children: ReactNode }) {
  const session = useSession();
  const pathname = usePathname().replace(/\/$/, "");
  if (PUBLIC_PATHS.has(pathname)) return children;
  if (session === null) return <Redirect to="/login/" />;
  if (session === undefined) return null;
  return children;
}
