import Markdown, { type Components } from "react-markdown";
import remarkGfm from "remark-gfm";
import { External } from "./ui";

// The page already has its h1, so the text's headings start one level down.
const COMPONENTS: Components = {
  a: ({ href, children }) => <External href={href}>{children}</External>,
  h1: "h2",
  h2: "h3",
  h3: "h4",
};

/** Markdown as formatted text. */
export function Prose({ children }: { children: string }) {
  return (
    <div className="prose">
      <Markdown remarkPlugins={[remarkGfm]} components={COMPONENTS}>
        {children}
      </Markdown>
    </div>
  );
}
