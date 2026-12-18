import type { Metadata } from "next";
import { AuthPage } from "@/components/auth-page";

export const metadata: Metadata = { title: "Sign in · Viko Coding Practice" };

export default function LoginPage() {
  return <AuthPage mode="sign-in" />;
}
