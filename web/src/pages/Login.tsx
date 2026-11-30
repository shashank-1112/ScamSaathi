import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { api } from "../api";

const BOT_NUMBER = import.meta.env.VITE_BOT_NUMBER ?? "919000000000";

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const [status, setStatus] = useState<"idle" | "working" | "error">("idle");
  const [message, setMessage] = useState("");
  const tried = useRef(false);
  const from = (location.state as { from?: string } | null)?.from ?? "/";

  useEffect(() => {
    const token = new URLSearchParams(window.location.hash.slice(1)).get("token");
    if (!token || tried.current) return;
    tried.current = true;
    // Remove the token from the address bar and history straight away.
    window.history.replaceState(null, "", "/login");
    setStatus("working");
    api
      .exchange(token)
      .then(() => navigate(from, { replace: true }))
      .catch((e) => {
        setStatus("error");
        setMessage(e.message);
      });
  }, [navigate, from]);

  const demo = async () => {
    setStatus("working");
    try {
      await api.devSeed();
      navigate("/", { replace: true });
    } catch (e) {
      setStatus("error");
      setMessage(e instanceof Error ? e.message : "Could not load the demo.");
    }
  };

  const waLink = `https://wa.me/${BOT_NUMBER}?text=DASHBOARD`;

  return (
    <div className="login">
      <div className="login-card">
        <img src="/icon.svg" alt="" width={56} height={56} />
        <h1>ScamSaathi Family</h1>
        <p className="lede">See which messages your parents checked and get alerted before they reply, click or pay.</p>

        {status === "working" ? (
          <p className="muted" aria-busy="true">Logging you in…</p>
        ) : (
          <>
            {status === "error" && <p className="error-note" role="alert">{message}</p>}
            <ol className="login-steps">
              <li>Open WhatsApp and send <b>DASHBOARD</b> to ScamSaathi.</li>
              <li>Tap the login link it sends back. It works once, for 15 minutes.</li>
            </ol>
            <a className="btn-primary wide" href={waLink} target="_blank" rel="noreferrer">
              Open ScamSaathi on WhatsApp
            </a>
            <p className="muted small">
              ScamSaathi number: <span className="mono">+{BOT_NUMBER}</span>
            </p>
            {import.meta.env.DEV && (
              <button className="btn-quiet wide" onClick={demo}>
                Load demo family (development only)
              </button>
            )}
          </>
        )}
      </div>
    </div>
  );
}
