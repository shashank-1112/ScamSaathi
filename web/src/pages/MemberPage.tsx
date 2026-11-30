import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { ErrorNote, Loading, RiskChip, useLoad } from "../components/ui";
import { dateTime } from "../format";

const FILTERS = [
  { key: "all", label: "All" },
  { key: "flagged", label: "Flagged" },
  { key: "high", label: "High risk" },
  { key: "low", label: "No scam signs" },
] as const;

export default function MemberPage() {
  const id = Number(useParams().id);
  const [filter, setFilter] = useState<(typeof FILTERS)[number]["key"]>("all");
  const { data, error } = useLoad(() => api.memberChecks(id, filter), [id, filter]);

  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  const { member, checks } = data;

  return (
    <div className="stack-lg">
      <Link to="/" className="back">← Overview</Link>
      <section className="hero">
        <div>
          <h1>{member.name}</h1>
          <p className="muted">{member.phone}</p>
        </div>
        <a className="btn-primary" href={`tel:${member.call}`}>Call {member.name}</a>
      </section>

      {!member.share_snippets && (
        <p className="info-note">
          {member.name} shares results only, not message text. They can send <b>SHARE MESSAGES</b> to ScamSaathi to let you
          see a short, masked copy.
        </p>
      )}

      <div className="segmented" role="tablist" aria-label="Filter checks">
        {FILTERS.map((f) => (
          <button key={f.key} role="tab" aria-selected={filter === f.key} onClick={() => setFilter(f.key)}>
            {f.label}
          </button>
        ))}
      </div>

      {checks.length === 0 ? (
        <p className="muted">No checks here yet. When {member.name} forwards a message to ScamSaathi, it shows up here.</p>
      ) : (
        <ol className="timeline">
          {checks.map((c) => (
            <li key={c.id} className={`timeline-item stripe-${c.risk}`}>
              <div className="timeline-top">
                <RiskChip risk={c.risk} />
                <span className="muted small">{dateTime(c.created_at)}</span>
              </div>
              <p className="strong">{c.category === "unknown" ? "General message" : c.category_label}</p>
              {c.snippet && <blockquote className="snippet">{c.snippet}</blockquote>}
              {c.reasons.length > 0 && (
                <ul className="reasons">
                  {c.reasons.slice(0, 3).map((r) => <li key={r.code}>{r.text}</li>)}
                </ul>
              )}
              {c.domains.length > 0 && <p className="muted small mono">Links: {c.domains.join(", ")}</p>}
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
