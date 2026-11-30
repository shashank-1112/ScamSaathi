import { useState } from "react";
import { api } from "../api";
import AlertCard from "../components/AlertCard";
import { ErrorNote, Loading, useLoad } from "../components/ui";

export default function AlertsPage() {
  const [status, setStatus] = useState<"open" | "all">("open");
  const { data, error } = useLoad(() => api.alerts(status), [status]);

  return (
    <div className="stack-lg">
      <h1>Alerts</h1>
      <div className="segmented" role="tablist" aria-label="Filter alerts">
        <button role="tab" aria-selected={status === "open"} onClick={() => setStatus("open")}>Needs a call</button>
        <button role="tab" aria-selected={status === "all"} onClick={() => setStatus("all")}>All alerts</button>
      </div>
      {error && <ErrorNote message={error} />}
      {!data && !error && <Loading />}
      {data && data.alerts.length === 0 && (
        <p className="muted">{status === "open" ? "No alerts need a call right now." : "No alerts yet."}</p>
      )}
      {data && data.alerts.length > 0 && (
        <div className="grid-cards">{data.alerts.map((a) => <AlertCard key={a.id} alert={a} />)}</div>
      )}
    </div>
  );
}
