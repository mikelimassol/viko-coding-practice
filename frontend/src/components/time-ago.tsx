import { timeAgo } from "@/lib/format";

/** "2 hours ago", with the exact time as a tooltip. */
export function TimeAgo({ timestamp }: { timestamp: string }) {
  return (
    <time dateTime={timestamp} title={new Date(timestamp).toLocaleString()}>
      {timeAgo(timestamp)}
    </time>
  );
}
