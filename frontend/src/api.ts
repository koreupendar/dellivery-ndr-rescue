import { createClient } from "@supabase/supabase-js";
export const supa =
  typeof window !== "undefined" && import.meta.env.VITE_SUPABASE_URL
    ? createClient(
        import.meta.env.VITE_SUPABASE_URL,
        import.meta.env.VITE_SUPABASE_ANON_KEY,
        {
          auth: {
            persistSession: true,
            storage: window.sessionStorage,
            storageKey: "rescue-staff",
            detectSessionInUrl: false,
            autoRefreshToken: true,
          },
        },
      )
    : null;
export const root = import.meta.env.VITE_API_URL || "";
export type Settings = {
  name: string;
  color: string;
  logo: string;
  image?: string;
  tone: string;
  greeting: string;
  actions: string[];
  languages: string[];
  handoff: number;
};
export type Brand = { name: string; id: string; settings: Partial<Settings> };
export type Row = {
  id: string;
  awb: string;
  brand: string;
  brand_id: string;
  reason: string;
  lang: string;
  state: string;
  outcome: string;
  updated: number;
  created: number;
  failed: number;
  resolved: number;
  amount: number;
  mode: string;
  city: string;
  attempt: number;
  version: number;
  owner: string;
  priority: string;
  why: string;
  responded: boolean;
  sentiment?: string;
  escalation?: string;
  reminded?: boolean;
};
export type Desk = {
  next_offset?: number | null;
  revision?: string;
  unchanged?: boolean;
  staff_session?: boolean;
  rows: Row[];
  brands: Brand[];
  usage: [string, string, number, number, number, number, number][];
  failed_jobs?: { id: string; kind: string; tries: number; error: string }[];
  role: string;
  tenant: string;
  demo: boolean;
};
export type Msg = { id: number; text: string; role: string; at: number };
export type Detail = Row & {
  demo: boolean;
  messages: Msg[];
  days: string[];
  mine: boolean;
  ticket: string;
  settings: Partial<Settings>;
  summary: string;
  sentiment: string;
  pending: { nonce?: string; kind?: string; data?: Record<string, string> };
  actions: {
    kind: string;
    status: string;
    at: number;
    evidence: string;
    attempts: number;
    error: string;
  }[];
  history: { at: number; event: string }[];
};
export const lang: Record<string, string> = {
  en: "English",
  hi: "हिन्दी",
  hinglish: "Hinglish",
  ta: "தமிழ்",
};
export const reason: Record<string, string> = {
  CUSTOMER_NOT_REACHABLE: "Unreachable",
  ADDRESS_ISSUE: "Address issue",
  COD_NOT_READY: "Cash not ready",
  FUTURE_DELIVERY_REQUESTED: "Later delivery",
  CUSTOMER_REFUSED: "Refused",
};
export const states: Record<string, string> = {
  waiting: "Awaiting reply",
  confirmation: "Confirming",
  resolved: "Resolved",
  human: "Needs support",
  address: "Address",
  date: "Choosing date",
  slot: "Choosing slot",
  pending: "Processing",
  uncertain: "Verifying",
  opted_out: "Opted out",
  payment_pending: "Payment pending",
  closed: "Closed",
};
export const kinds: Record<string, string> = {
  reattempt: "Reschedule",
  address: "Update address",
  "payment-mode": "Pay online",
  rto: "Return order",
};
export const open = (c: Row) =>
  !["resolved", "closed", "payment_pending", "opted_out"].includes(c.state);
export const clock = (at: number) =>
  new Date(at * 1000).toLocaleTimeString("en-IN", {
    timeZone: "Asia/Kolkata",
    hour: "2-digit",
    minute: "2-digit",
  });
export const ago = (at: number) => {
  let min = Math.floor((Date.now() / 1000 - at) / 60);
  return min < 1
    ? "Just now"
    : min < 60
      ? min + "m ago"
      : min < 1440
        ? Math.floor(min / 60) + "h ago"
        : Math.floor(min / 1440) + "d ago";
};
export const money = (v: number) => "₹" + v.toLocaleString("en-IN");
export const dateKey = (ms: number) =>
  new Date(ms + 19800000).toISOString().slice(0, 10);
export function shipmentStats(rows: Row[]) {
  const latest = new Map<string, Row>();
  const contacted = new Set<string>();
  for (const row of rows) {
    const id = JSON.stringify([row.brand_id, row.awb]);
    const prev = latest.get(id);
    if (
      !prev ||
      row.failed > prev.failed ||
      (row.failed === prev.failed && row.attempt > prev.attempt)
    )
      latest.set(id, row);
    if (row.responded) contacted.add(id);
  }
  const rescued = [...latest.values()].filter(
    (x) =>
      x.state === "resolved" && ["address", "reattempt"].includes(x.outcome),
  ).length;
  return {
    total: latest.size,
    contacted: contacted.size,
    rescued,
    rate: latest.size ? (100 * rescued) / latest.size : null,
  };
}

export function costPerRescue(spend: string, confirmed: string, total: number) {
  const n = Number(confirmed),
    amount = Number(spend);
  if (
    !spend.trim() ||
    !Number.isFinite(amount) ||
    amount < 0 ||
    !Number.isInteger(n) ||
    n <= 0 ||
    n > total
  )
    return null;
  return amount / n;
}

export function getStats(rows: Row[]) {
  const resolved = rows.filter((x) => x.resolved > 0 && x.state === "resolved");
  const mins = resolved
    .map((x) => (x.resolved - x.failed) / 60)
    .sort((a, b) => a - b);
  const mid = Math.floor(mins.length / 2);
  return {
    total: rows.length,
    open: rows.filter(open).length,
    needs: rows.filter((x) => x.state == "human").length,
    resolved: resolved.length,
    actions: rows.filter((x) => ["address", "reattempt"].includes(x.outcome))
      .length,
    median: mins.length
      ? Math.round((mins[mid] + mins[mins.length - 1 - mid]) / 2)
      : null,
  };
}
export function group(values: string[]) {
  return Object.entries(
    values.reduce<Record<string, number>>((a, k) => {
      a[k] = (a[k] || 0) + 1;
      return a;
    }, {}),
  ).sort((a, b) => b[1] - a[1]);
}
export async function api<T>(
  path: string,
  token = "",
  body?: unknown,
  method = body ? "POST" : "GET",
): Promise<T> {
  const r = await fetch(root + path, {
    method,
    headers: {
      ...(body ? { "Content-Type": "application/json" } : {}),
      ...(token ? { Authorization: "Bearer " + token } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(65000),
  });
  const v = await r
    .json()
    .catch(() => ({ detail: "Could not reach the service" }));
  if (
    r.status === 401 &&
    (path.startsWith("/api/cases/") || path.startsWith("/api/desk"))
  )
    throw new Error("Session expired");
  if (!r.ok || v.detail)
    throw new Error(v.detail || "The service is unavailable");
  return v;
}

// Commit one consistent desk view. Never calculate analytics from a partial page.
export async function loadDesk(
  token: string,
  previous?: Desk,
  read = api,
): Promise<Desk> {
  for (let attempt = 0; attempt < 3; attempt++) {
    const base = "/api/desk?limit=500&compact=true&snapshot=true";
    const first = await read<Desk>(
      base +
        (previous?.revision
          ? "&known=" + encodeURIComponent(previous.revision)
          : ""),
      token,
    );
    if (first.unchanged && previous && first.revision === previous.revision)
      return { ...first, rows: previous.rows };
    let offset = first.next_offset;
    const rows = [...first.rows];
    while (offset != null) {
      if (offset !== rows.length || !offset)
        throw new Error("Invalid desk page");
      const next = await read<Desk>(base + "&offset=" + offset, token);
      if (next.revision !== first.revision) break;
      rows.push(...next.rows);
      if (next.next_offset != null && next.next_offset <= offset)
        throw new Error("Invalid desk page");
      offset = next.next_offset;
    }
    if (offset == null && new Set(rows.map((r) => r.id)).size === rows.length)
      return { ...first, rows, next_offset: null };
  }
  throw new Error("Queue changed during refresh. Please refresh again.");
}

// Published aggregate counts only. No sample transcripts are bundled.
export const replaySample = { total: 300, reattempt: 97, address: 55 };
export function freeTierEstimate(rescues: number) {
  const spend = 0; // Scenario in INR, assuming all service usage stays covered.
  return costPerRescue(String(spend), String(rescues), rescues);
}
