import type { AlertItem, Invite, Me, MemberChecks, Overview } from "./types";

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method,
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      // The API rejects writes without this header (CSRF protection).
      "X-Requested-With": "scamsaathi",
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) {
    let message = "Something went wrong. Please try again.";
    try {
      const data = await res.json();
      if (typeof data.detail === "string") message = data.detail;
    } catch {
      /* keep the default message */
    }
    throw new ApiError(res.status, message);
  }
  return res.json() as Promise<T>;
}

export const api = {
  exchange: (token: string) => request<{ ok: true }>("POST", "/auth/exchange", { token }),
  logout: () => request<{ ok: true }>("POST", "/auth/logout"),
  me: () => request<Me>("GET", "/me"),
  updateMe: (body: Partial<Pick<Me, "name" | "language">>) => request<{ ok: true }>("PATCH", "/me", body),
  updateFamily: (alert_min_risk: "high" | "medium") => request<{ ok: true }>("PATCH", "/family", { alert_min_risk }),
  overview: () => request<Overview>("GET", "/overview"),
  memberChecks: (id: number, risk = "all") => request<MemberChecks>("GET", `/members/${id}/checks?risk=${risk}`),
  renameMember: (id: number, relation: string) => request<{ ok: true }>("PATCH", `/members/${id}`, { relation }),
  removeMember: (id: number) => request<{ ok: true }>("DELETE", `/members/${id}`),
  alerts: (status: "open" | "all" = "all") => request<{ alerts: AlertItem[] }>("GET", `/alerts?status=${status}`),
  alert: (id: number) => request<AlertItem>("GET", `/alerts/${id}`),
  handleAlert: (id: number, note: string) => request<AlertItem>("POST", `/alerts/${id}/handle`, { note }),
  createInvite: (relation: string) => request<Invite>("POST", "/invites", { relation }),
  cancelInvite: (code: string) => request<{ ok: true }>("DELETE", `/invites/${code}`),
  devSeed: () => request<{ ok: true }>("POST", "/dev/seed"),
};
