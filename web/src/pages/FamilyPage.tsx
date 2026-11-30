import { useState } from "react";
import { api } from "../api";
import { CopyButton, ErrorNote, Loading, useLoad } from "../components/ui";
import { dateTime } from "../format";
import type { Invite } from "../types";

const RELATIONS = ["Aai", "Baba", "Mummy", "Papa", "Aaji", "Ajoba", "Dadi", "Dada"];

function InviteBox({ invite, onCancel }: { invite: Invite; onCancel: () => void }) {
  const shareText =
    `Namaste! I've set up ScamSaathi for you. Before replying to any doubtful message, forward it to ScamSaathi on WhatsApp.\n\n` +
    `Tap this link and press Send to join: ${invite.wa_link}`;
  return (
    <div className="invite">
      <div className="invite-top">
        <div>
          <p className="muted small">Code for {invite.relation ?? "family member"}</p>
          <p className="invite-code mono">{invite.code}</p>
        </div>
        <button className="btn-quiet" onClick={onCancel}>Cancel</button>
      </div>
      <p className="small">
        Send this to them. They tap the link and press Send in WhatsApp. Expires {dateTime(invite.expires_at)}.
      </p>
      <div className="row">
        <a className="btn-primary" href={`https://wa.me/?text=${encodeURIComponent(shareText)}`} target="_blank" rel="noreferrer">
          Share on WhatsApp
        </a>
        <CopyButton text={shareText} label="Copy message" />
      </div>
    </div>
  );
}

export default function FamilyPage() {
  const { data, error, reload } = useLoad(api.overview);
  const [relation, setRelation] = useState("Aai");
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState("");
  const [confirmRemove, setConfirmRemove] = useState<number | null>(null);

  const run = async (fn: () => Promise<unknown>) => {
    setBusy(true);
    setActionError("");
    try {
      await fn();
      reload();
    } catch (e) {
      setActionError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  };

  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;

  return (
    <div className="stack-lg narrow">
      <h1>Family</h1>

      <section className="panel stack">
        <h2>Add someone to protect</h2>
        <p className="muted">They forward doubtful messages to ScamSaathi. You're alerted when one looks dangerous.</p>
        <form
          className="row"
          onSubmit={(e) => {
            e.preventDefault();
            run(() => api.createInvite(relation));
          }}
        >
          <label htmlFor="relation" className="sr-only">Relation</label>
          <input id="relation" list="relations" value={relation} maxLength={40} onChange={(e) => setRelation(e.target.value)} />
          <datalist id="relations">{RELATIONS.map((r) => <option key={r} value={r} />)}</datalist>
          <button className="btn-primary" disabled={busy || !relation.trim()}>Create invite</button>
        </form>
        {actionError && <ErrorNote message={actionError} />}
        {data.pending_invites.map((inv) => (
          <InviteBox key={inv.code} invite={inv} onCancel={() => run(() => api.cancelInvite(inv.code))} />
        ))}
      </section>

      <section className="stack">
        <h2>Protected now</h2>
        {data.members.length === 0 && <p className="muted">Nobody yet. Create an invite above.</p>}
        <ul className="member-list">
          {data.members.map((m) => (
            <li key={m.membership_id} className="member-row">
              <span className="avatar" aria-hidden="true">{m.name.slice(0, 1).toUpperCase()}</span>
              <div className="grow">
                <strong>{m.name}</strong>
                <p className="muted small">
                  {m.phone} · {m.share_snippets ? "Shares masked message text" : "Shares results only"}
                </p>
              </div>
              {confirmRemove === m.membership_id ? (
                <div className="row">
                  <button className="btn-danger" disabled={busy} onClick={() => run(() => api.removeMember(m.membership_id))}>
                    Remove
                  </button>
                  <button className="btn-quiet" onClick={() => setConfirmRemove(null)}>Keep</button>
                </div>
              ) : (
                <button className="btn-quiet" onClick={() => setConfirmRemove(m.membership_id)}>Remove…</button>
              )}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
