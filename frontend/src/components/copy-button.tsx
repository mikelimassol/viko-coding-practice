"use client";

import { useEffect, useState } from "react";
import { Button } from "./ui";

const LABEL_MS = 2000;

/** Copies text to the clipboard, and shows the outcome on the button for a moment. */
export function CopyButton({ text }: { text: string }) {
  const [label, setLabel] = useState("Copy");

  useEffect(() => {
    if (label === "Copy") return;
    const timer = setTimeout(() => setLabel("Copy"), LABEL_MS);
    return () => clearTimeout(timer);
  }, [label]);

  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setLabel("Copied");
    } catch {
      setLabel("Could not copy");
    }
  }

  return (
    <Button onClick={copy}>
      <span aria-live="polite">{label}</span>
    </Button>
  );
}
