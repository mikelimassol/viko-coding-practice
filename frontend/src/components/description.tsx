import Markdown, { type Components } from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ExerciseDetail, Source } from "@/lib/types";
import { Output } from "./results";
import { External } from "./ui";

// The page already has its h1, so the prompt's headings start one level down.
const COMPONENTS: Components = {
  a: ({ href, children }) => <External href={href}>{children}</External>,
  h1: "h2",
  h2: "h3",
  h3: "h4",
};

export function Description({ exercise }: { exercise: ExerciseDetail }) {
  const { prompt, examples, constraints, source } = exercise;
  return (
    <div className="space-y-6">
      <div className="prompt">
        <Markdown remarkPlugins={[remarkGfm]} components={COMPONENTS}>
          {prompt}
        </Markdown>
      </div>
      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Examples</h2>
        {examples.map((example) => (
          <div key={example.input} className="rounded-md border border-line p-3">
            <dl className="space-y-2">
              <Output label="Input" text={example.input} />
              <Output label="Output" text={example.output} />
            </dl>
            {example.explanation && <p className="mt-2 text-sm">{example.explanation}</p>}
          </div>
        ))}
      </section>
      {constraints.length > 0 && (
        <section>
          <h2 className="text-lg font-semibold">Constraints</h2>
          <ul className="mt-2 list-disc pl-6">
            {constraints.map((constraint) => (
              <li key={constraint}>{constraint}</li>
            ))}
          </ul>
        </section>
      )}
      {source && <Attribution source={source} />}
    </div>
  );
}

function Attribution({ source }: { source: Source }) {
  const { name, url, license, originalSource, originalSourceUrl } = source;
  return (
    <p className="border-t border-line pt-4 text-sm text-muted">
      From <External href={url}>{name}</External>, {license} licence.
      {originalSource && (
        <>
          {" "}
          Original source:{" "}
          {originalSourceUrl ? <External href={originalSourceUrl}>{originalSource}</External> : originalSource}
        </>
      )}
    </p>
  );
}
