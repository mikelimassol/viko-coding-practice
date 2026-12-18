import type { Metadata } from "next";
import { AuthGate } from "@/components/auth-gate";
import { SiteHeader } from "@/components/site-header";
import "./globals.css";

export const metadata: Metadata = {
  title: "Viko Coding Practice",
  description: "Practise Python coding interview problems.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="antialiased">
      <body>
        <SiteHeader />
        <main className="mx-auto max-w-5xl px-6 py-10">
          <AuthGate>{children}</AuthGate>
        </main>
      </body>
    </html>
  );
}
