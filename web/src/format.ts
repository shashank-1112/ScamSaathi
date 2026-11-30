import type { Risk } from "./types";

export const RISK_TEXT: Record<Risk, string> = {
  high: "High risk",
  medium: "Suspicious",
  low: "No scam signs",
};

export function timeAgo(iso: string | null): string {
  if (!iso) return "Never";
  const secs = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (secs < 60) return "Just now";
  const mins = Math.floor(secs / 60);
  if (mins < 60) return `${mins} min ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours} h ago`;
  const days = Math.floor(hours / 24);
  if (days === 1) return "Yesterday";
  if (days < 7) return `${days} days ago`;
  return new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}

export function dateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", {
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
  });
}

export function weekday(isoDate: string): string {
  return new Date(isoDate + "T00:00:00").toLocaleDateString("en-IN", { weekday: "short" });
}
