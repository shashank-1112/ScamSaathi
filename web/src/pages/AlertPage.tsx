import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { ErrorNote, Loading, RiskChip, useLoad } from "../components/ui";
import { dateTime } from "../format";

export default function AlertPage() {
  const id = Number(useParams().id);
  const { data: alert, error, setData } = useLoad(() => api.alert(id), [id]);
  const [note, setNote] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");

  if (error) return <ErrorNote message={error} />;
  if (!alert) return <Loading />;
  const c = alert.check;

  const markHandled = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSaveError("");
    try {
      setData(await api.handleAlert(alert.id, note));
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : "Could not save.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="stack-lg narrow">
      <Link to="/alerts" className="back">← All alerts</Link>

      <section className={`panel stripe-${c.risk}`}>
        <div className="panel-head">
          <RiskChip risk={c.risk} />
          <span className="muted small">{dateTime(alert.created_at)}</span>
        </div>
        <h1>{c.category === "unknown" ? "Suspicious message" : c.category_label}</h1>
        <p className="lede">{alert.member.name} forwarded this message to ScamSaathi.</p>

        {c.snippet ? (
          <blockquote className="snippet">{c.snippet}</blockquote>
        ) : (
          <p className="muted small">The message text is private. {alert.member.name} shares results only.</p>
        )}

        {c.reasons.length > 0 && (
          <>
            <h2 className="h3">Why it was flagged</h2>
            <ul className="reasons">{c.reasons.map((r) => <li key={r.code}>{r.text}</li>)}</ul>
          </>
        )}
        {c.domains.length > 0 && <p className="muted small mono">Links in the message: {c.domains.join(", ")}</p>}
        <p className="muted small">
          ScamSaathi already told {alert.member.name} not to click, call or pay, and to report at 1930 if money was lost.
        </p>
      </section>

      {alert.member.phone && !alert.handled_at && (
        <a className="btn-primary wide" href={`tel:+${alert.member.phone}`}>Call {alert.member.name} now</a>
      )}

      {alert.handled_at ? (
        <section className="panel handled">
          <h2 className="h3">Handled {dateTime(alert.handled_at)}</h2>
          {alert.note && <p>{alert.note}</p>}
        </section>
      ) : (
        <form className="panel stack" onSubmit={markHandled}>
          <label htmlFor="note" className="strong">After you've spoken to them</label>
          <textarea
            id="note"
            rows={3}
            maxLength={280}
            placeholder="Optional note, e.g. Called Aai, she didn't click the link"
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />
          {saveError && <ErrorNote message={saveError} />}
          <button className="btn-secondary" disabled={saving}>{saving ? "Saving…" : "Mark as handled"}</button>
        </form>
      )}
    </div>
  );
}
