import { api } from "./api";

export const AUTOSAVE_DELAY_MS = 800;

/** `saving` also covers the wait before a save starts, so "saved" is never early. */
export type SaveStatus = "saved" | "saving" | "failed";

/**
 * Keeps one exercise's draft saved: 800 ms after the last edit, one save at a time, with
 * the newest code last. It lives outside React, so its ordering does not depend on renders.
 */
export class DraftSaver {
  status: SaveStatus = "saved";
  private code: string;
  /** The last code the server confirmed. */
  private saved: string;
  private sending: string | null = null;
  private saves = 0;
  private timer: ReturnType<typeof setTimeout> | undefined;
  private running: Promise<void> | null = null;
  private readonly listeners = new Set<() => void>();

  constructor(
    private readonly slug: string,
    code: string,
  ) {
    this.code = code;
    this.saved = code;
  }

  subscribe = (listener: () => void) => {
    this.listeners.add(listener);
    return () => void this.listeners.delete(listener);
  };

  getStatus = () => this.status;

  edit(code: string) {
    this.code = code;
    clearTimeout(this.timer);
    if (code === this.saved && !this.running) return this.setStatus("saved");
    this.setStatus("saving");
    this.timer = setTimeout(() => this.save(), AUTOSAVE_DELAY_MS);
  }

  /** Saves now. A save that is already running picks up the newest code itself. */
  save(): Promise<void> {
    clearTimeout(this.timer);
    this.running ??= this.saveUntilCurrent().finally(() => (this.running = null));
    return this.running;
  }

  /** Sends unsaved code at once, because the page or the editor is going away. */
  flush() {
    if (this.code === this.saved) return;
    if (!this.running) void this.save();
    else if (this.code !== this.sending) this.put(this.code).catch(() => undefined);
  }

  /**
   * Runs `send` with the current code. The server stores judged code as the draft, so a
   * save in flight finishes first (it must not overwrite it) and no other save is needed.
   */
  async judge<T>(send: (code: string) => Promise<T>): Promise<T> {
    clearTimeout(this.timer);
    await this.running;
    const { code, saves } = this;
    try {
      const result = await send(code);
      // A save that finished meanwhile is newer than the judged code, and the server kept it.
      if (this.saves === saves) this.saved = code;
      if (this.code === this.saved && !this.running) this.setStatus("saved");
      return result;
    } catch (error) {
      void this.save();
      throw error;
    }
  }

  private async saveUntilCurrent() {
    while (this.code !== this.saved) {
      this.setStatus("saving");
      this.sending = this.code;
      try {
        await this.put(this.sending);
      } catch {
        return this.setStatus("failed");
      }
      this.saved = this.sending;
      this.saves += 1;
    }
    this.setStatus("saved");
  }

  private put(code: string): Promise<void> {
    // keepalive lets the request finish after the page is gone.
    return api(`/api/exercises/${this.slug}/draft`, { method: "PUT", json: { code }, keepalive: true });
  }

  private setStatus(status: SaveStatus) {
    if (status === this.status) return;
    this.status = status;
    this.listeners.forEach((listener) => listener());
  }
}
