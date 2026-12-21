import { useCallback, useSyncExternalStore } from "react";

const KEY = "tutor-open";
const listeners = new Set<() => void>();

function subscribe(listener: () => void) {
  listeners.add(listener);
  window.addEventListener("storage", listener);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", listener);
  };
}

const read = () => localStorage.getItem(KEY) === "true";

/** Whether the tutor drawer is open, remembered by this browser. */
export function useTutorOpen() {
  const open = useSyncExternalStore(subscribe, read, () => false);
  const setOpen = useCallback((next: boolean) => {
    localStorage.setItem(KEY, String(next));
    listeners.forEach((listener) => listener());
  }, []);
  return [open, setOpen] as const;
}
