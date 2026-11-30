import { useState } from "react";
import { api } from "../api";
import { useSession } from "../App";
import { ErrorNote } from "../components/ui";

export default function SettingsPage() {
  const { me, refresh } = useSession();
  const [name, setName] = useState(me.name ?? "");
  const [saved, setSaved] = useState("");
  const [error, setError] = useState("");

  const save = async (fn: () => Promise<unknown>, what: string) => {
    setError("");
    setSaved("");
    try {
      await fn();
      await refresh();
      setSaved(what);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not save.");
    }
  };

  return (
    <div className="stack-lg narrow">
      <h1>Settings</h1>
      {saved && <p className="ok-note" role="status">{saved}</p>}
      {error && <ErrorNote message={error} />}

      <section className="panel stack">
        <h2>When should we alert you?</h2>
        <fieldset className="choices">
          <legend className="sr-only">Alert level</legend>
          <label className="choice">
            <input
              type="radio"
              name="alert"
              checked={me.family.alert_min_risk === "high"}
              onChange={() => save(() => api.updateFamily("high"), "Alerts: high risk only")}
            />
            <span><b>High risk only</b><br /><span className="muted small">Fewer alerts. Only clear scams.</span></span>
          </label>
          <label className="choice">
            <input
              type="radio"
              name="alert"
              checked={me.family.alert_min_risk === "medium"}
              onChange={() => save(() => api.updateFamily("medium"), "Alerts: suspicious and high risk")}
            />
            <span><b>Suspicious and high risk</b><br /><span className="muted small">More alerts. Good for parents new to smartphones.</span></span>
          </label>
        </fieldset>
      </section>

      <section className="panel stack">
        <h2>Your details</h2>
        <form className="row" onSubmit={(e) => { e.preventDefault(); save(() => api.updateMe({ name }), "Name saved"); }}>
          <label htmlFor="name" className="sr-only">Your name</label>
          <input id="name" value={name} maxLength={80} placeholder="Your name (shown to your parents)" onChange={(e) => setName(e.target.value)} />
          <button className="btn-secondary">Save</button>
        </form>
        <label htmlFor="lang" className="strong">Language for alerts</label>
        <select id="lang" value={me.language} onChange={(e) => save(() => api.updateMe({ language: e.target.value as "en" | "hi" | "mr" }), "Language saved")}>
          <option value="en">English</option>
          <option value="hi">हिंदी</option>
          <option value="mr">मराठी</option>
        </select>
        <p className="muted small">Signed in as {me.phone}</p>
      </section>

      <button
        className="btn-quiet"
        onClick={async () => {
          await api.logout().catch(() => undefined);
          window.location.assign("/login");
        }}
      >
        Log out
      </button>

      <section className="panel stack">
        <h2>Plan</h2>
        <p>
          {me.plan === "family"
            ? "Family plan: detailed AI checks for everyone you protect."
            : "Free plan: unlimited rule-based checks, plus 5 detailed AI checks per person per day."}
        </p>
      </section>
    </div>
  );
}
