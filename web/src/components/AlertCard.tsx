import { Link } from "react-router-dom";
import { timeAgo } from "../format";
import type { AlertItem } from "../types";
import { RiskChip } from "./ui";

export default function AlertCard({ alert }: { alert: AlertItem }) {
  const c = alert.check;
  return (
    <Link to={`/alerts/${alert.id}`} className={`alert-card stripe-${c.risk}`}>
      <div className="alert-card-top">
        <strong>{alert.member.name}</strong>
        <RiskChip risk={c.risk} />
      </div>
      <p className="alert-card-cat">{c.category_label}</p>
      <p className="muted small">
        {timeAgo(alert.created_at)}
        {alert.handled_at ? " · Handled" : " · Needs a call"}
      </p>
    </Link>
  );
}
