export type Risk = "low" | "medium" | "high";

export interface Me {
  id: number;
  name: string | null;
  phone: string;
  language: "en" | "hi" | "mr";
  plan: "free" | "family";
  family: { id: number; alert_min_risk: "high" | "medium" };
  bot_number: string;
}

export interface CheckItem {
  id: number;
  risk: Risk;
  category: string;
  category_label: string;
  reasons: { code: string; text: string }[];
  domains: string[];
  snippet: string | null;
  source: "text" | "image";
  ai_used: boolean;
  created_at: string;
}

export interface AlertItem {
  id: number;
  member: { membership_id: number | null; name: string; phone: string | null };
  check: CheckItem;
  whatsapp_sent: boolean;
  handled_at: string | null;
  note: string | null;
  created_at: string;
}

export interface MemberSummary {
  membership_id: number;
  name: string;
  relation: string | null;
  phone: string;
  call: string;
  share_snippets: boolean;
  joined_at: string;
  last_check_at: string | null;
  checks_7d: number;
  high_7d: number;
  medium_7d: number;
  open_alerts: number;
}

export interface Invite {
  code: string;
  relation: string | null;
  expires_at: string;
  join_text: string;
  wa_link: string;
}

export interface Overview {
  members: MemberSummary[];
  stats: {
    checks_7d: number;
    flagged_7d: number;
    high_7d: number;
    top_category: { code: string; label: string; count: number } | null;
    by_day: { date: string; checks: number; flagged: number }[];
  };
  open_alerts: AlertItem[];
  pending_invites: Invite[];
}

export interface MemberChecks {
  member: { membership_id: number; name: string; phone: string; call: string; share_snippets: boolean };
  checks: CheckItem[];
}
