type Props<Option extends string> = {
  label: string;
  options: Option[];
  current: Option;
  onChange: (option: Option) => void;
};

/** A row of buttons, one of which is chosen. */
export function Switcher<Option extends string>({ label, options, current, onChange }: Props<Option>) {
  return (
    <div role="group" aria-label={label} className="flex w-fit max-w-full flex-wrap gap-1 rounded-xl border border-line bg-surface p-1">
      {options.map((option) => (
        <button
          key={option}
          type="button"
          aria-pressed={option === current}
          onClick={() => onChange(option)}
          className="rounded-lg px-3 py-1.5 text-sm font-medium text-muted transition aria-pressed:bg-accent-soft aria-pressed:text-accent"
        >
          {option}
        </button>
      ))}
    </div>
  );
}
