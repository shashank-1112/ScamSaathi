import { Link } from "react-router-dom";
import { api } from "../api";
import { useSession } from "../App";
import AlertCard from "../components/AlertCard";
import { ErrorNote, Loading, useLoad, WeekChart } from "../components/ui";
import { timeAgo } from "../format";
import type { MemberSummary } from "../types";

function memberStatus(m: MemberSummary): { label: string; tone: "high" | "medium" | "low" | "idle" } {
  if (m.open_alerts > 0) return { label: `${m.open_alerts} alert${m.open_alerts > 1 ? "s" : ""} to check`, tone: "high" };
  if (m.medium_7d > 0) return { label: "Some suspicious messages", tone: "medium" };
  if (m.checks_7d > 0) return { label: "All good this week", tone: "low" };
  return { label: "No checks this week", tone: "idle" };
}

export default function OverviewPage() {
  const { me } = useSession();
  const { data, error } = useLoad(api.overview);

  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading label="Loading your family…" />;

  const { members, stats, open_alerts } = data;
  const greeting = me.name ? `Namaste, ${me.name.split(" ")[0]}` : "Namaste";

  return (
    <div className="stack-lg">
      <section className="hero">
        <div>
          <h1>{greeting}</h1>
          <p className="lede">
            {open_alerts.length > 0
              ? `${open_alerts.length} message${open_alerts.length > 1 ? "s" : ""} need your attention. Call before they reply, click or pay.`
              : members.length > 0
                ? "No open alerts. Your family is covered."
                : "Add your parents so you're alerted when they receive a scam."}
          </p>
        </div>
        {members.length === 0 && <Link className="btn-primary" to="/family">Add a parent</Link>}
      </section>

      {open_alerts.length > 0 && (
        <section aria-labelledby="attention" className="stack">
          <h2 id="attention">Needs your attention</h2>
          <div className="grid-cards">
            {open_alerts.map((a) => <AlertCard key={a.id} alert={a} />)}
          </div>
        </section>
      )}

      {members.length > 0 && (
        <section aria-labelledby="people" className="stack">
          <h2 id="people">People you protect</h2>
          <div className="grid-cards">
            {members.map((m) => {
              const s = memberStatus(m);
              return (
                <Link key={m.membership_id} to={`/members/${m.membership_id}`} className="member-card">
                  <div className="member-head">
                    <span className="avatar" aria-hidden="true">{m.name.slice(0, 1).toUpperCase()}</span>
                    <div>
                      <strong>{m.name}</strong>
                      <p className="muted small">Last check {timeAgo(m.last_check_at).toLowerCase()}</p>
                    </div>
                  </div>
                  <p className={`status status-${s.tone}`}>{s.label}</p>
                  <dl className="mini-stats">
                    <div><dt>Checked</dt><dd>{m.checks_7d}</dd></div>
                    <div><dt>High risk</dt><dd>{m.high_7d}</dd></div>
                    <div><dt>Suspicious</dt><dd>{m.medium_7d}</dd></div>
                  </dl>
                </Link>
              );
            })}
          </div>
        </section>
      )}

      <section aria-labelledby="week" className="panel">
        <div className="panel-head">
          <h2 id="week">This week</h2>
          <span className="muted small">Last 7 days</span>
        </div>
        <div className="week">
          <dl className="big-stats">
            <div><dt>Messages checked</dt><dd>{stats.checks_7d}</dd></div>
            <div><dt>Scams flagged</dt><dd className="tone-high">{stats.flagged_7d}</dd></div>
            <div>
              <dt>Most common</dt>
              <dd className="dd-text">{stats.top_category ? `${stats.top_category.label} (${stats.top_category.count})` : "None yet"}</dd>
            </div>
          </dl>
          <WeekChart days={stats.by_day} />
        </div>
      </section>
    </div>
  );
}
