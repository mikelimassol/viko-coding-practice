type SelectProps = {
  label: string;
  value: string;
  options: [string, string][];
  /** The name of the first option, which has an empty value. */
  first?: string;
  onChange: (value: string) => void;
};

export function Select({ label, value, options, first = "All", onChange }: SelectProps) {
  return (
    <label className="text-sm font-semibold">
      {label}
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="mt-1 block max-w-full rounded-lg border border-control bg-surface px-3 py-2 font-normal"
      >
        <option value="">{first}</option>
        {options.map(([option, text]) => (
          <option key={option} value={option}>
            {text}
          </option>
        ))}
      </select>
    </label>
  );
}

type CheckboxProps = { label: string; checked: boolean; onChange: (checked: boolean) => void };

export function Checkbox({ label, checked, onChange }: CheckboxProps) {
  return (
    <label className="flex items-center gap-2 py-2 text-sm font-semibold">
      <input
        type="checkbox"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
        className="size-4 accent-accent"
      />
      {label}
    </label>
  );
}
