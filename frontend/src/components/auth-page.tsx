"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { isSignUpOpen, useSession } from "@/lib/session";
import { AuthForm } from "./auth-form";
import { Redirect } from "./redirect";

type Mode = "sign-in" | "sign-up";

const TITLES: Record<Mode, string> = { "sign-in": "Sign in", "sign-up": "Create your account" };

/**
 * The sign-in or sign-up page. A signed-in visitor goes to the library, and the
 * sign-up page says so when sign-up is closed.
 */
export function AuthPage({ mode }: { mode: Mode }) {
  const session = useSession();
  // undefined until the server answers; a failed check counts as closed.
  const [signUpOpen, setSignUpOpen] = useState<boolean | undefined>();

  useEffect(() => {
    let current = true;
    isSignUpOpen().then(
      (open) => current && setSignUpOpen(open),
      () => current && setSignUpOpen(false),
    );
    return () => {
      current = false;
    };
  }, []);

  if (session) return <Redirect to="/" />;
  if (session === undefined || signUpOpen === undefined) return null;

  if (mode === "sign-up" && !signUpOpen) {
    return (
      <div className="mx-auto max-w-sm">
        <h1 className="text-2xl font-semibold tracking-tight">Sign-up is closed</h1>
        <p className="mt-2 text-muted">An account already exists, so no one else can sign up.</p>
        <p className="mt-6">
          <Link href="/login/" className="font-semibold text-accent hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-sm rounded-2xl border border-line bg-surface p-6 shadow-xs sm:mt-8 sm:p-8">
      <h1 className="mb-6 text-2xl font-semibold tracking-tight">{TITLES[mode]}</h1>
      <AuthForm mode={mode} signUpOpen={signUpOpen} />
    </div>
  );
}
