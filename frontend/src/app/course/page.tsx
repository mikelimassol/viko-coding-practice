import type { Metadata } from "next";
import { CoursePage } from "@/components/course";

export const metadata: Metadata = { title: "Essentials course · Viko Coding Practice" };

export default function Page() {
  return <CoursePage />;
}
