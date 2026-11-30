import { useEffect, useState } from "react";
import { RISK_TEXT, weekday } from "../format";
import type { Risk } from "../types";

export function RiskChip({ risk }: { risk: Risk }) {
  return <span className={`chip chip-${risk}`}>{RISK_TEXT[risk]}</span>;
}

/** Loads data once and exposes loading/error state plus a reload function. */
export function useLoad<T>(load: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState("");
  const [tick, setTick] = useState(0);
  useEffect(() => {
    let alive = true;
    setError("");
    load()
      .then((d) => alive && setData(d))
      .catch((e) => alive && setError(e instanceof Error ? e.message : "Could not load."));
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);
  return { data, error, reload: () => setTick((t) => t + 1), setData };
}

export function Loading({ label = "Loading…" }: { label?: string }) {
  return <p className="muted" aria-busy="true">{label}</p>;
}

export function ErrorNote({ message }: { message: string }) {
  return <p className="error-note" role="alert">{message}</p>;
}

/** Seven-day bars: total checks in a light bar, flagged ones in the risk colour on top. */
export function WeekChart({ days }: { days: { date: string; checks: number; flagged: number }[] }) {
  const max = Math.max(1, ...days.map((d) => d.checks));
  const h = 96;
  return (
    <figure className="week-chart">
      <svg viewBox={`0 0 ${days.length * 44} ${h + 22}`} role="img" aria-label="Messages checked per day this week">
        {days.map((d, i) => {
          const total = (d.checks / max) * h;
          const flagged = (d.flagged / max) * h;
          const x = i * 44 + 10;
          return (
            <g key={d.date}>
              <title>{`${weekday(d.date)}: ${d.checks} checked, ${d.flagged} flagged`}</title>
              <rect x={x} y={h - total} width={24} height={Math.max(total, 1)} rx={4} className="bar-total" />
              {d.flagged > 0 && <rect x={x} y={h - flagged} width={24} height={flagged} rx={4} className="bar-flagged" />}
              <text x={x + 12} y={h + 16} textAnchor="middle" className="bar-label">{weekday(d.date)}</text>
            </g>
          );
        })}
      </svg>
      <figcaption className="legend">
        <span><i className="swatch swatch-total" /> Checked</span>
        <span><i className="swatch swatch-flagged" /> Flagged</span>
      </figcaption>
    </figure>
  );
}

export function CopyButton({ text, label = "Copy" }: { text: string; label?: string }) {
  const [done, setDone] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setDone(true);
      setTimeout(() => setDone(false), 1800);
    } catch {
      /* clipboard blocked: the text is visible and selectable anyway */
    }
  };
  return (
    <button type="button" className="btn-quiet" onClick={copy}>
      {done ? "Copied" : label}
    </button>
  );
}
