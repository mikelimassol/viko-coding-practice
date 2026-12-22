import { GeistMono } from "geist/font/mono";
import { GeistSans } from "geist/font/sans";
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
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable} antialiased`}>
      <body>
        <SiteHeader />
        {/* A page with a data-wide element, such as the workspace, uses the full width. */}
        <main className="mx-auto max-w-5xl px-4 py-6 sm:px-6 sm:py-10 has-data-wide:max-w-none has-data-wide:py-4">
          <AuthGate>{children}</AuthGate>
        </main>
      </body>
    </html>
  );
}
