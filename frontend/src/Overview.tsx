import { useEffect, useState } from "react";
import {
  Package,
  Clock3,
  CircleCheckBig,
  Headphones,
  ArrowUpRight,
  Activity,
} from "lucide-react";
import {
  api,
  Row,
  getStats,
  shipmentStats,
  costPerRescue,
  freeTierEstimate,
  replaySample,
  group,
  reason,
  dateKey,
  open,
  lang,
  states,
  Desk,
} from "./api";
const colors = [
  "#168767",
  "#92d6b4",
  "#f9ba64",
  "#888ad4",
  "#88bce5",
  "#9fa9b0",
];
function series(rows: Row[], n: number) {
  const today = Date.now();
  return Array.from({ length: n }, (_, i) => {
    const date = new Date(today - (n - i - 1) * 86400000),
      key = dateKey(+date);
    return {
      label: date.toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        timeZone: "Asia/Kolkata",
      }),
      all: rows.filter((x) => dateKey(x.failed * 1000) === key).length,
      done: rows.filter(
        (x) => x.state === "resolved" && dateKey(x.resolved * 1000) === key,
      ).length,
    };
  });
}
function Line({
  values,
  color,
  id,
  scale,
  dash = false,
}: {
  values: number[];
  color: string;
  id: string;
  scale: number;
  dash?: boolean;
}) {
  const small = id !== "area",
    w = small ? 86 : 600,
    h = small ? 26 : 165;
  const pts = values.map((v, i) => [
    (w * i) / (values.length - 1),
    h - (v * h) / scale,
  ]);
  const path = pts
    .map(([x, y], i) => {
      if (!i) return "M" + x + "," + y;
      const [a, b] = pts[i - 1],
        m = (a + x) / 2;
      return "C" + [m, b, m, y, x, y].join(",");
    })
    .join(" ");
  return (
    <g>
      {!dash && (
        <>
          <defs>
            <linearGradient id={id} x2="0" y2="1">
              <stop stopColor={color} stopOpacity=".24" />
              <stop offset="1" stopColor={color} stopOpacity=".01" />
            </linearGradient>
          </defs>
          <path
            d={path + "L" + w + "," + h + "L0," + h + "Z"}
            fill={"url(#" + id + ")"}
          />
        </>
      )}
      <path
        d={path}
        stroke={color}
        fill="none"
        strokeWidth={small ? 1.8 : 2.5}
        vectorEffect="non-scaling-stroke"
        strokeDasharray={dash ? "5 5" : undefined}
      />
      {!small &&
        pts.map(([x, y], j) => (
          <circle
            key={j}
            cx={x}
            cy={y}
            r="3"
            fill="white"
            stroke={color}
            strokeWidth="2"
          />
        ))}
    </g>
  );
}
type Props = { rows: Row[]; n: number };
export function Cards({ rows, n, go }: Props & { go: (k: string) => void }) {
  const s = getStats(rows);
  const cards = [
    ["All NDRs", s.total, Package, "all", "#168767"],
    ["Open cases", s.open, Clock3, "open", "#df922e"],
    ["Resolved", s.resolved, CircleCheckBig, "resolved", "#427fcd"],
    ["Needs support", s.needs, Headphones, "human", "#9768c9"],
  ] as const;
  return (
    <div className="kpis">
      {cards.map(([label, v, Icon, key, color]) => {
        const trend = series(
          rows.filter(
            (c) =>
              key === "all" || (key === "open" ? open(c) : c.state === key),
          ),
          n,
        ).map((d) => d.all);
        return (
          <button className="panel kpi" key={key} onClick={() => go(key)}>
            <div className="flex items-center gap-2">
              <span
                className="mini-icon"
                style={{ color, background: color + "16" }}
              >
                <Icon size={17} />
              </span>
              {label}
              <ArrowUpRight size={15} className="ml-auto text-slate-400" />
            </div>
            <div className="flex items-end justify-between">
              <strong>{v.toLocaleString("en-IN")}</strong>
              <svg width="90" height="33" viewBox="-1 -3 89 32">
                <Line
                  values={trend}
                  color={color}
                  id={key}
                  scale={Math.max(1, ...trend)}
                />
              </svg>
            </div>
          </button>
        );
      })}
    </div>
  );
}
export function Charts({ rows, n }: Props) {
  const [hover, focus] = useState<number | null>(null);
  const d = series(rows, n),
    y = Math.max(
      4,
      Math.ceil(Math.max(...d.map((x) => Math.max(x.all, x.done))) / 4) * 4,
    );
  const groups = group(rows.map((x) => reason[x.reason] || x.reason));
  let pos = 0;
  return (
    <div className="charts">
      <section className="panel plot">
        <div className="title">
          <h3>Recovery activity</h3>
          <div className="legend">
            <i /> NDRs <i /> Resolved
          </div>
        </div>
        <div
          className="graph"
          role="img"
          aria-label={d
            .map(
              (x) => x.label + " " + x.all + " cases, " + x.done + " resolved",
            )
            .join(", ")}
          onMouseLeave={() => focus(null)}
        >
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} className="axis" style={{ bottom: i * 25 + "%" }}>
              <span>{(y * i) / 4}</span>
            </div>
          ))}
          <svg viewBox="0 0 600 165" preserveAspectRatio="none">
            <Line
              values={d.map((x) => x.all)}
              scale={y}
              id="area"
              color={colors[0]}
            />
            <Line
              values={d.map((x) => x.done)}
              scale={y}
              id="area"
              color="#8a8cd9"
              dash
            />
          </svg>
          {d.map((x, i) => (
            <div
              key={i}
              onPointerEnter={() => focus(i)}
              className="tick"
              style={{ left: (i * 100) / (n - 1) + "%", width: 100 / n + "%" }}
            >
              {(n <= 7 || i % Math.ceil(n / 6) === 0) && <span>{x.label}</span>}
            </div>
          ))}
          {hover !== null && d[hover] && (
            <div
              className="tip"
              style={{
                left: Math.min(75, Math.max(2, (hover * 100) / (n - 1))) + "%",
              }}
            >
              {d[hover].label} · {d[hover].all} NDRs
              <br />
              {d[hover].done} resolved
            </div>
          )}
        </div>
      </section>
      <section className="panel reasons">
        <div className="title">
          <h3>Failure reasons</h3>
          <Activity size={17} />
        </div>
        <div className="reasons-inner">
          <div className="reason-wheel">
            <svg viewBox="0 0 120 120">
              <circle
                cx="60"
                cy="60"
                r="49"
                stroke="#edf1ef"
                strokeWidth="15"
                fill="none"
              />
              {groups.map(([name, v], i) => {
                let start = pos;
                pos += (100 * v) / rows.length;
                return (
                  <circle
                    key={name}
                    cx="60"
                    cy="60"
                    r="49"
                    fill="none"
                    strokeWidth="15"
                    stroke={colors[i % 6]}
                    pathLength={100}
                    strokeDasharray={Math.max(0.2, pos - start - 1) + " 100"}
                    strokeDashoffset={-start}
                    transform="rotate(-90 60 60)"
                  />
                );
              })}
            </svg>
            <b>
              {rows.length}
              <small>Total NDRs</small>
            </b>
          </div>
          <div className="distribution">
            {groups.map(([name, v], i) => (
              <div key={name}>
                <i style={{ background: colors[i % 6] }} />
                {name}
                <b title={v + " cases"}>
                  {Math.round((100 * v) / rows.length)}%
                </b>
              </div>
            ))}
            {!groups.length && "No events yet"}
          </div>
        </div>
      </section>
    </div>
  );
}
export function Analytics({
  desk,
  rows,
  n,
  token,
  reload,
}: Props & { desk: Desk; token: string; reload: () => void }) {
  const [result, report] = useState("");
  const [ops, update] = useState<{
    agents: Record<
      string,
      { claims: number; replies: number; releases: number }
    >;
    issues: {
      case_id: string;
      awb: string;
      kind: string;
      status: string;
      tries: number;
      error: string;
      due: number | null;
    }[];
    worker: boolean;
    heartbeat_at?: number;
    gaps?: number;
    longest_gap?: number;
    at: number;
  }>();
  const [opsError, fail] = useState(false);
  useEffect(() => {
    if (desk.role === "brand") return;
    let active = true;
    const refresh = () =>
      api<NonNullable<typeof ops>>("/api/operations", token)
        .then((v) => {
          if (active) {
            update(v);
            fail(false);
          }
        })
        .catch(() => {
          if (active) fail(true);
        });
    refresh();
    const timer = setInterval(() => {
      if (!document.hidden) refresh();
    }, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [desk.role, token]);
  const s = getStats(rows);
  const shipments = shipmentStats(rows);
  const [spend, setSpend] = useState("");
  const [confirmed, setConfirmed] = useState("");
  const estimate = freeTierEstimate(shipments.rescued);
  const sampleCount = replaySample.reattempt + replaySample.address;
  const sampleEstimate = freeTierEstimate(sampleCount);
  const cost = costPerRescue(spend, confirmed, shipments.total);
  return (
    <>
      <Charts rows={rows} n={n} />
      <div className="analytics">
        {[
          ["Contacted · replied", shipments.contacted],
          ["Resolved cases", s.resolved],
          [
            "Rescued · action proxy",
            shipments.rate === null ? "—" : shipments.rate.toFixed(1) + "%",
          ],
          [
            "Chats started within 30 min",
            rows.filter((x) => x.created - x.failed <= 1800).length,
          ],
          ["Median resolution", s.median === null ? "—" : s.median + " min"],
          ["Recovery actions", s.actions],
          [
            "Payment pending",
            rows.filter((x) => x.state === "payment_pending").length,
          ],
          ["Reminders sent", rows.filter((x) => x.reminded).length],
          [
            "Unassigned escalations",
            rows.filter((x) => x.state === "human" && !x.owner).length,
          ],
          ["Urgent cases", rows.filter((x) => x.priority === "Urgent").length],
          ["Replies received", rows.filter((x) => x.responded).length],
          ["Awaiting reply", rows.filter((x) => x.state === "waiting").length],
        ].map(([label, v]) => (
          <article key={label} className="panel">
            <p>{label}</p>
            <h2>{v}</h2>
          </article>
        ))}
      </div>
      <div className="charts">
        {["Outcomes", "Languages"].map((name, i) => (
          <section className="panel bars" key={name}>
            <h3>{name}</h3>
            {group(
              rows.map((x) =>
                i ? lang[x.lang] : x.outcome || states[x.state],
              ),
            ).map(([k, v]) => (
              <div key={k}>
                <label>
                  {k}
                  <strong>{v}</strong>
                </label>
                <div>
                  <div style={{ width: (v * 100) / rows.length + "%" }} />
                </div>
              </div>
            ))}
          </section>
        ))}
      </div>
      <div className="charts">
        {(
          [
            [
              "Sentiment cues",
              rows
                .filter((x) => x.responded)
                .map((x) => x.sentiment || "Unknown"),
            ],
            [
              "Open escalations",
              rows
                .filter((x) => x.state === "human")
                .map((x) => x.escalation || "Needs review"),
            ],
            [
              "Current agent workload",
              rows
                .filter((x) => x.state === "human")
                .map((x) => x.owner || "Unassigned"),
            ],
          ] as const
        ).map(([title, values]) => (
          <section key={title} className="panel bars">
            <h3>{title}</h3>
            {!values.length && <p>No cases in this period.</p>}
            {group(values).map(([key, count]) => (
              <div key={key}>
                <label>
                  {key}
                  <strong>{count}</strong>
                </label>
                <div>
                  <div style={{ width: (100 * count) / values.length + "%" }} />
                </div>
              </div>
            ))}
          </section>
        ))}
      </div>
      {opsError && (
        <p role="alert" className="error">
          Operations data unavailable. Check the connection.
        </p>
      )}
      {ops && (
        <section className="panel pad">
          <h3>Agent activity · Last 7 days</h3>
          {!Object.keys(ops.agents).length && (
            <p>No staff activity in this period.</p>
          )}
          {Object.entries(ops.agents).map(([id, v]) => (
            <p key={id}>
              {id} · {v.claims} claims · {v.replies} replies · {v.releases}{" "}
              handed back
            </p>
          ))}
          <h3>Carrier follow-up · Latest 50 exceptions</h3>
          {!desk.demo && ops.heartbeat_at && (
            <p>
              Last worker check-in{" "}
              {new Date(ops.heartbeat_at * 1000).toLocaleString("en-IN", {
                timeZone: "Asia/Kolkata",
              })}{" "}
              IST. In the last seven days, {ops.gaps ?? 0} recorded gaps of at
              least 150 seconds.
              {!!ops.longest_gap &&
                " Longest gap " + ops.longest_gap + " seconds."}
            </p>
          )}
          {!desk.demo && !ops.worker && (
            <p role="alert" className="error">
              Worker heartbeat missing. Check the service before making changes.
            </p>
          )}
          {!ops.issues.length && <p>No failed or uncertain carrier actions.</p>}
          {ops.issues.map((j, i) => (
            <p key={j.case_id + i}>
              {j.awb} · {j.kind} · {j.status} · {j.tries} attempts ·{" "}
              {j.error || "Awaiting evidence"} ·{" "}
              {j.due
                ? "Next check " +
                  new Date(j.due * 1000).toLocaleString("en-IN", {
                    timeZone: "Asia/Kolkata",
                  }) +
                  " IST"
                : "Review the shipment timeline before further changes."}
            </p>
          ))}
        </section>
      )}
      <section className="panel pad">
        <h3>Cost and measurement</h3>
        <section
          aria-label="Free-tier estimate"
          className="my-4 rounded-xl border border-emerald-200 bg-emerald-50 p-5 text-emerald-950"
        >
          <h4 className="font-semibold">Estimated cost per rescued shipment</h4>
          <div className="mt-3 grid gap-4 sm:grid-cols-2">
            <div>
              <div className="text-sm">
                {desk.demo ? "Demo" : "Selected period"} · {n} days
              </div>
              <strong className="block text-2xl" data-testid="period-cost">
                {estimate === null
                  ? "No qualifying shipments"
                  : "₹" + estimate.toFixed(2)}
              </strong>
              <div className="text-sm">
                {estimate === null
                  ? "Estimate unavailable for this period"
                  : "₹0 ÷ " + shipments.rescued + " qualifying shipments"}
              </div>
            </div>
            <div>
              <div className="text-sm">
                Offline benchmark · {replaySample.total} conversations
              </div>
              <strong className="block text-2xl" data-testid="sample-cost">
                {sampleEstimate === null
                  ? "Unavailable"
                  : "₹" + sampleEstimate.toFixed(2)}
              </strong>
              <div className="text-sm">
                ₹0 ÷ {sampleCount} simulated rescues · {replaySample.reattempt}{" "}
                reattempts + {replaySample.address} address corrections
              </div>
            </div>
          </div>
          <div className="mt-4 text-sm leading-relaxed">
            Assumes free allowances cover hosting, database, AI and web chat.
            Excludes staff time and delivery costs. A verified action counts as
            a rescue estimate. Final delivery is unconfirmed.
          </div>
        </section>
        <p>
          {shipments.rescued} of {shipments.total} shipments had an address
          correction or reattempt verified on their latest case in this period.
          This proxy excludes returns and pending payments. Contacted counts
          unique shipments with a customer reply. The sandbox cannot verify
          final delivery or avoided returns.
        </p>
        <p>
          Time to resolution runs from failed attempt to verified action,
          including returns. Starting a chat does not prove customer reach. All
          dates use IST.
        </p>
        <h3>Cost per confirmed rescue</h3>
        <p>
          Use independently verified outcomes and total costs for the selected
          period. These inputs stay in this tab.
        </p>
        <div className="flex flex-wrap items-end gap-4">
          <label>
            Cost (₹)
            <input
              className="block rounded border p-2"
              type="number"
              min="0"
              step="0.01"
              value={spend}
              onChange={(e) => setSpend(e.target.value)}
            />
          </label>
          <label>
            Confirmed rescues
            <input
              className="block rounded border p-2"
              type="number"
              min="1"
              max={shipments.total}
              value={confirmed}
              onChange={(e) => setConfirmed(e.target.value)}
            />
          </label>
          <output className="py-2">
            {cost === null
              ? "Awaiting valid figures"
              : "₹" + cost.toFixed(2) + " per rescue"}
          </output>
        </div>
        {desk.role === "admin" && (
          <>
            <h3>Failed background jobs</h3>
            {!desk.failed_jobs?.length && <p>No eligible retries.</p>}
            {desk.failed_jobs?.map((j) => (
              <p key={j.id}>
                {j.kind} · {j.tries} attempts · {j.error}{" "}
                <button
                  className="btn"
                  onClick={async () => {
                    try {
                      await api("/api/jobs/" + j.id + "/retry", token, {});
                      report("Retry queued");
                      reload();
                    } catch (e) {
                      report((e as Error).message);
                    }
                  }}
                >
                  Retry
                </button>
              </p>
            ))}
            {desk.demo && (
              <>
                <h3>Try the delivery classifier</h3>
                <p>
                  Send “Please bring parcel again” as a fixed example. No
                  shipment or customer details are shared. Two previews are
                  available each day across the demo.
                </p>
                <button
                  className="btn"
                  disabled={result === "Checking example…"}
                  onClick={async () => {
                    report("Checking example…");
                    try {
                      const v = await api<{
                        available: boolean;
                        model: string;
                        intent: string;
                        sentiment: string;
                        ms: number;
                        tokens: number;
                      }>("/api/demo/inference", token, {});
                      report(
                        v.available
                          ? [
                              v.model,
                              v.intent,
                              v.sentiment,
                              v.ms + " ms",
                              v.tokens + " tokens",
                            ].join(" · ")
                          : "Live preview unavailable or daily limit reached. The demo still works with local rules.",
                      );
                      reload();
                    } catch (e) {
                      report((e as Error).message);
                    }
                  }}
                >
                  Run example
                </button>
              </>
            )}
            <p role="status">{result}</p>
            <h3>AI usage · Retained cases</h3>
            {desk.usage.length ? (
              desk.usage.map(([p, m, c, t, amt, ms, failures]) => (
                <p key={p + m}>
                  {p} / {m} · {c} requests · {failures || 0} failed · {t} tokens
                  · USD {amt.toFixed(4)} reserved · {Math.round(ms)} ms average
                </p>
              ))
            ) : (
              <p>No provider calls recorded. Local rules are active.</p>
            )}
          </>
        )}
      </section>
    </>
  );
}
