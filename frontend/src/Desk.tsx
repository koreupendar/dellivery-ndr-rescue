import { useState, useEffect, useRef } from "react";
import {
  ArrowRight,
  Search,
  ChevronRight,
  ChevronLeft,
  Send,
  X,
  SlidersHorizontal,
  ArrowUpDown,
  Headphones,
  Smartphone,
  Check,
  Package,
  Link2,
} from "lucide-react";
import {
  Row,
  Detail,
  clock,
  open,
  api,
  ago,
  reason,
  states,
  lang,
  money,
  Settings,
  kinds,
  Brand,
} from "./api";
import { Messages } from "./Chat";

export function Badge({ c }: { c: Row }) {
  return (
    <span className={"badge " + c.state}>
      <i />
      {states[c.state] || c.state}
    </span>
  );
}
export function Queue({
  rows,
  compact = false,
  choose,
  go,
  filter,
}: {
  rows: Row[];
  compact?: boolean;
  choose: (id: string) => void;
  go: (k: string) => void;
  filter: string;
}) {
  const [q, search] = useState(""),
    [status, pick] = useState(filter),
    [more, expand] = useState(false),
    [brand, select] = useState(""),
    [language, speak] = useState(""),
    [priority, rank] = useState(""),
    [p, page] = useState(0),
    [asc, sort] = useState(false);
  useEffect(() => {
    page(0);
  }, [q, brand, language, priority, status, asc]);
  const matches = rows
    .filter(
      (c) =>
        (status === "all" ||
          (status === "open" ? open(c) : status === c.state)) &&
        (!language || c.lang === language) &&
        (!brand || brand === c.brand) &&
        (!priority || c.priority === priority) &&
        [c.awb, c.brand, c.city, reason[c.reason] || c.reason]
          .join(" ")
          .toLowerCase()
          .includes(q.toLowerCase().trim()),
    )
    .sort((a, b) => (asc ? a.updated - b.updated : b.updated - a.updated));
  const max = Math.max(0, Math.ceil(matches.length / 12) - 1),
    offset = compact ? 0 : Math.min(p, max) * 12;
  return (
    <section className="panel queue">
      <div className="title">
        {compact ? (
          <>
            <div className="inline">
              <h3>Recent cases</h3>
              <span className="quantity">{rows.length}</span>
            </div>
            <button className="plain" onClick={() => go("all")}>
              View queue <ArrowRight size={15} />
            </button>
          </>
        ) : (
          <>
            <label className="search">
              <Search size={17} />
              <input
                value={q}
                onChange={(e) => search(e.target.value)}
                aria-label="Search cases"
                placeholder="Search AWB, brand or city"
              />
            </label>
            <div className="inline">
              <select
                aria-label="Status"
                value={status}
                onChange={(e) => pick(e.target.value)}
              >
                {Object.entries({
                  all: "All statuses",
                  open: "Open cases",
                  ...states,
                }).map(([k, v]) => (
                  <option value={k} key={k}>
                    {v}
                  </option>
                ))}
              </select>
              <button className="btn" onClick={() => expand(!more)}>
                <SlidersHorizontal size={15} />
                Filters{brand || language || priority ? " •" : ""}
              </button>
            </div>
          </>
        )}
      </div>
      {!compact && more && (
        <div className="filters">
          <select
            aria-label="Brand"
            value={brand}
            onChange={(e) => select(e.target.value)}
          >
            <option value="">All brands</option>
            {[...new Set(rows.map((c) => c.brand))].sort().map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
          <select
            aria-label="Preferred language"
            value={language}
            onChange={(e) => speak(e.target.value)}
          >
            <option value="">All languages</option>
            {Object.entries(lang).map(([k, v]) => (
              <option value={k} key={k}>
                {v}
              </option>
            ))}
          </select>
          <select
            aria-label="Priority"
            value={priority}
            onChange={(e) => rank(e.target.value)}
          >
            <option value="">All priorities</option>
            {["Normal", "High", "Urgent"].map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
          <button
            className="plain"
            onClick={() => {
              pick("all");
              search("");
              rank("");
              select("");
              speak("");
            }}
          >
            Reset filters
          </button>
        </div>
      )}
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Shipment</th>
              <th>Brand</th>
              <th>Failure reason</th>
              <th>Status</th>
              <th>Language</th>
              {!compact && (
                <>
                  <th>Priority</th>
                  <th>Agent</th>
                </>
              )}
              <th>
                <button className="inline" onClick={() => sort(!asc)}>
                  Updated
                  <ArrowUpDown size={13} />
                </button>
              </th>
              <th />
            </tr>
          </thead>
          <tbody>
            {matches.slice(offset, offset + (compact ? 6 : 12)).map((c) => (
              <tr key={c.id} onClick={() => choose(c.id)}>
                <td>
                  <button
                    className="awb"
                    onClick={(e) => {
                      e.stopPropagation();
                      choose(c.id);
                    }}
                  >
                    {c.awb}
                  </button>
                  <small>{c.city}</small>
                </td>
                <td>
                  <div className="brand-name">
                    <span className={"initial i" + (c.brand.charCodeAt(0) % 5)}>
                      {c.brand[0]}
                    </span>
                    {c.brand}
                  </div>
                </td>
                <td>{reason[c.reason] || c.reason}</td>
                <td>
                  <Badge c={c} />
                </td>
                <td>{lang[c.lang]}</td>
                {!compact && (
                  <>
                    <td title={c.why}>{c.priority}</td>
                    <td>{c.owner || "—"}</td>
                  </>
                )}
                <td>{ago(c.updated)}</td>
                <td>
                  <ChevronRight size={16} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!matches.length && (
        <div className="empty">
          <Package />
          <h3>No matching cases</h3>
          {compact
            ? "No events for this period."
            : "Check the search text and filters."}
        </div>
      )}
      {!compact && (
        <div className="pages">
          <span>
            {matches.length ? offset + 1 : 0}–
            {Math.min(offset + 12, matches.length)} of {matches.length}
          </span>
          <div className="inline">
            <button
              className="btn"
              aria-label="Previous page"
              disabled={!offset}
              onClick={() => page(p - 1)}
            >
              <ChevronLeft size={15} />
            </button>
            {Math.min(p, max) + 1} / {max + 1}
            <button
              className="btn"
              aria-label="Next page"
              disabled={p >= max}
              onClick={() => page(p + 1)}
            >
              <ChevronRight size={15} />
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

export function Drawer({
  revision,
  id,
  token,
  close,
  preview,
  role,
  reload,
}: {
  id: string;
  token: string;
  close: () => void;
  revision: number;
  preview: (t: string) => void;
  role: string;
  reload: () => void;
}) {
  const [c, set] = useState<Detail>(),
    [text, write] = useState(""),
    [err, warn] = useState(""),
    [busy, wait] = useState(false),
    [copied, copy] = useState(false);
  const [draft, suggest] = useState<{
    available: boolean;
    model: string;
    summary: string;
    reply: string;
    version: number;
    sentiment: string;
    day: string;
    slot: string;
  }>();
  const [draftBusy, drafting] = useState(false);
  const ref = useRef<HTMLDialogElement>(null);
  const path = "/api/cases/" + id;
  useEffect(() => {
    let live = true;
    const get = () =>
      api<Detail>(path, token)
        .then((x) => {
          if (live) set((old) => (old && old.version > x.version ? old : x));
        })
        .catch((e) => warn(e.message));
    get();
    if (!ref.current?.open) ref.current?.showModal();
    const interval = setInterval(() => {
      if (!document.hidden) get();
    }, 7000);
    return () => {
      live = false;
      clearInterval(interval);
    };
  }, [path, token, revision]);
  async function act(action: string, reason = "") {
    if (!c) return;
    wait(true);
    warn("");
    try {
      if (action === "link" || action === "copy") {
        const res = await api<{ token: string }>(path + "/link", token, {});
        if (action === "link") preview(res.token);
        else {
          await navigator.clipboard.writeText(
            location.origin + "/#chat/" + c.id + "/" + res.token,
          );
          copy(true);
          setTimeout(() => copy(false), 3500);
        }
      } else {
        set(
          await api<Detail>(path + "/control", token, {
            action,
            version: c.version,
            text: reason || text,
          }),
        );
        write("");
        reload();
      }
    } catch (e) {
      warn((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <dialog
      aria-labelledby="case-heading"
      ref={ref}
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="drawer">
        <div className="title">
          <h2 id="case-heading">{c?.awb || "Case details"}</h2>
          <button aria-label="Close case" className="btn" onClick={close}>
            <X size={17} />
          </button>
        </div>
        {err && (
          <p className="error" role="alert">
            {err}
          </p>
        )}
        {c && (
          <>
            <div className="summary">
              <div className="title">
                <strong>
                  {c.brand} · {c.city}
                </strong>
                <Badge c={c} />
              </div>
              <p>
                {reason[c.reason] || c.reason} · Attempt {c.attempt} · {c.mode}{" "}
                {money(c.amount)}
              </p>
              <p>
                {lang[c.lang]} · {c.priority} priority · {c.why}
              </p>
            </div>
            {role !== "brand" && (
              <>
                <div className="action-row">
                  {c.state !== "opted_out" && (
                    <>
                      <button
                        className="btn"
                        disabled={busy}
                        onClick={() => act("link")}
                      >
                        <Smartphone size={16} />
                        Customer chat
                      </button>
                      <button
                        aria-label="Copy 15-minute customer link"
                        title="Copy 15-minute customer link"
                        className="btn"
                        disabled={busy}
                        onClick={() => act("copy")}
                      >
                        {copied ? <Check size={16} /> : <Link2 size={16} />}
                      </button>
                    </>
                  )}
                  {open(c) && !["pending", "uncertain"].includes(c.state) && (
                    <button
                      disabled={busy || (!!c.owner && !c.mine)}
                      className="btn primary"
                      onClick={() => act(c.mine ? "release" : "take")}
                    >
                      <Headphones size={15} />
                      {c.mine
                        ? "Resume assistant"
                        : c.owner
                          ? "Assigned"
                          : "Take over"}
                    </button>
                  )}
                  {c.mine && c.state === "human" && (
                    <button
                      className="btn primary"
                      disabled={busy || !!text.trim()}
                      title={
                        text.trim()
                          ? "Send or clear your draft first"
                          : "Close this NDR on the desk"
                      }
                      onClick={() => {
                        if (
                          window.confirm(
                            "Close this NDR without a carrier update? For cancellations, use Request a return instead. This cannot be undone.",
                          )
                        )
                          void act("resolve");
                      }}
                    >
                      <Check size={15} />
                      Mark as resolved
                    </button>
                  )}
                </div>
                {c.mine &&
                  c.state === "human" &&
                  (c.settings.actions?.includes("rto") ?? true) && (
                    <details className="summary">
                      <summary className="cursor-pointer font-semibold">
                        Customer wants to cancel? Request a return
                      </summary>
                      <p>
                        The customer must confirm in chat before the carrier
                        receives the return request.
                      </p>
                      <form
                        className="flex flex-wrap gap-2"
                        onSubmit={(e) => {
                          e.preventDefault();
                          void act(
                            "request_return",
                            String(new FormData(e.currentTarget).get("reason")),
                          );
                        }}
                      >
                        <select
                          required
                          name="reason"
                          aria-label="Return reason"
                          defaultValue=""
                        >
                          <option value="" disabled>
                            Choose reason
                          </option>
                          {[
                            "Wrong product",
                            "Not ordered",
                            "No longer needed",
                            "Delivery delay",
                            "Payment issue",
                            "Other",
                          ].map((x) => (
                            <option key={x}>{x}</option>
                          ))}
                        </select>
                        <button
                          className="btn primary"
                          disabled={busy || !!text.trim()}
                        >
                          Ask customer to confirm
                        </button>
                      </form>
                    </details>
                  )}
                {c.state === "confirmation" && c.pending.kind === "rto" && (
                  <p role="status" className="summary">
                    Awaiting customer confirmation · Return not yet submitted
                  </p>
                )}
                {c.state === "resolved" && (
                  <p role="status" className="summary">
                    {c.outcome === "staff_resolution"
                      ? "Resolved by staff · Carrier status unchanged"
                      : "Resolved · Carrier action verified"}
                  </p>
                )}
                <Messages items={c.messages} staff />
                {open(c) && !["pending", "uncertain"].includes(c.state) && (
                  <section className="summary">
                    <div className="title">
                      <h3>AI assistance</h3>
                      <button
                        className="btn"
                        disabled={draftBusy}
                        onClick={async () => {
                          drafting(true);
                          warn("");
                          try {
                            const v = await api<NonNullable<typeof draft>>(
                              path + "/coach",
                              token,
                              {},
                            );
                            suggest(v);
                            if (!v.available)
                              warn(
                                "AI unavailable or daily limit reached. You can still reply manually.",
                              );
                            reload();
                          } catch (e) {
                            warn((e as Error).message);
                          } finally {
                            drafting(false);
                          }
                        }}
                      >
                        {draftBusy ? "Preparing…" : "Suggest reply"}
                      </button>
                    </div>
                    {draft?.available && draft.version === c.version ? (
                      <div aria-live="polite">
                        <p>{draft.summary}</p>
                        <p>
                          {draft.model} · {draft.sentiment}
                          {draft.day !== "unknown" ? " · " + draft.day : ""}
                          {draft.slot !== "unknown" ? " · " + draft.slot : ""}
                        </p>
                        <p>
                          <strong>Draft for review</strong> · {draft.reply}
                        </p>
                        {c.mine && (
                          <button
                            className="btn"
                            disabled={!!text}
                            onClick={() => write(draft.reply)}
                          >
                            Copy to reply box
                          </button>
                        )}
                      </div>
                    ) : (
                      <p>
                        Uses filtered delivery terms and case status. Review any
                        suggestion before sending.
                      </p>
                    )}
                  </section>
                )}
                {c.mine && (
                  <form
                    className="composer"
                    onSubmit={(e) => {
                      e.preventDefault();
                      act("message");
                    }}
                  >
                    <input
                      value={text}
                      aria-label="Agent message"
                      placeholder="Reply as an agent"
                      maxLength={600}
                      onChange={(e) => write(e.target.value)}
                    />
                    <button
                      disabled={!text.trim() || busy}
                      aria-label="Send reply"
                    >
                      <Send size={16} />
                    </button>
                  </form>
                )}
              </>
            )}
            <div className="summary">
              <h3>Case summary</h3>
              <p>
                {c.summary || "Waiting for the first customer reply."} ·{" "}
                {c.sentiment}
              </p>
              {c.pending.kind && (
                <p>
                  {states[c.state]} · {c.pending.kind} ·{" "}
                  {Object.values(c.pending.data || {}).join(" / ")}
                </p>
              )}
              <h3>Shipment timeline</h3>
              {!c.history.length && (
                <div className="event">
                  <span>{clock(c.failed)}</span> Delivery failed ·{" "}
                  {reason[c.reason] || c.reason}
                </div>
              )}
              {c.history.map((h, i) => (
                <div key={i} className="event">
                  <span>{clock(h.at)}</span>
                  {h.event}
                </div>
              ))}
              {!!c.actions.length && <h3>Carrier actions for this case</h3>}
              {c.actions.map((a, i) => (
                <div className="event" key={i}>
                  <span>{clock(a.at)}</span>
                  {a.kind} · {a.status} · {a.evidence} · {a.attempts} attempts{" "}
                  {a.error && " · HTTP " + a.error}
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </dialog>
  );
}

export function Brands({
  brands,
  token,
  reload,
}: {
  brands: Brand[];
  token: string;
  reload: () => void;
}) {
  const [id, select] = useState(brands[0]?.id || "");
  const brand = brands.find((b) => b.id === id) || brands[0];
  if (!brand) return <p>No brands ingested yet.</p>;
  return (
    <div className="brand-grid">
      <div className="panel brand-list">
        {brands.map((b) => (
          <button
            key={b.id}
            className={brand.id === b.id ? "selected" : ""}
            onClick={() => select(b.id)}
          >
            {b.settings.name || b.name}
            <ChevronRight size={16} />
          </button>
        ))}
      </div>
      <Editor key={brand.id} brand={brand} reload={reload} token={token} />
    </div>
  );
}
function Editor({
  brand,
  reload,
  token,
}: {
  brand: Brand;
  reload: () => void;
  token: string;
}) {
  const [s, config] = useState<Settings>({
    name: brand.name,
    color: "#12654d",
    logo: "",
    tone: "Friendly",
    greeting: "",
    languages: Object.keys(lang),
    actions: Object.keys(kinds),
    handoff: 2,
    ...brand.settings,
  });
  const [status, info] = useState("");
  function toggle(key: "actions" | "languages", k: string) {
    config({
      ...s,
      [key]: s[key].includes(k)
        ? s[key].filter((x) => x !== k)
        : [...s[key], k],
    });
  }
  return (
    <form
      className="panel editor"
      onSubmit={async (e) => {
        e.preventDefault();
        info("Saving…");
        try {
          await api("/api/brands/" + brand.id, token, s, "PUT");
          reload();
          info("Changes saved");
        } catch (e) {
          info((e as Error).message);
        }
      }}
    >
      <div className="preview" style={{ background: s.color }}>
        <b>
          {s.image ? (
            <img width={40} height={40} src={s.image} alt="" />
          ) : (
            s.logo || s.name[0]
          )}
        </b>
        {s.name}
      </div>
      <label>
        Brand logo (PNG or JPEG, up to 1 MB)
        <input
          type="file"
          accept="image/png,image/jpeg"
          onChange={async (e) => {
            const file = e.target.files?.[0];
            if (!file) return;
            if (
              file.size > 1048576 ||
              !["image/png", "image/jpeg"].includes(file.type)
            ) {
              info("Choose a PNG or JPEG under 1 MB");
              return;
            }
            try {
              const bitmap = await createImageBitmap(file, {
                resizeWidth: 40,
                resizeHeight: 40,
                resizeQuality: "high",
              });
              const canvas = document.createElement("canvas");
              canvas.width = 40;
              canvas.height = 40;
              canvas.getContext("2d")!.drawImage(bitmap, 0, 0);
              bitmap.close();
              const image = canvas.toDataURL("image/png");
              config((prev) => ({ ...prev, image }));
              info("Preview ready. Save to apply.");
            } catch {
              info("Unable to read this image");
            }
          }}
        />
      </label>
      {s.image && (
        <button
          type="button"
          className="plain"
          onClick={() => config({ ...s, image: "" })}
        >
          Remove logo
        </button>
      )}
      <label>
        Brand display name
        <input
          required
          maxLength={45}
          value={s.name}
          onChange={(e) => config({ ...s, name: e.target.value })}
        />
      </label>
      <div className="flex gap-4">
        <label>
          Monogram
          <input
            maxLength={3}
            value={s.logo}
            onChange={(e) => config({ ...s, logo: e.target.value })}
          />
        </label>
        <label>
          Theme
          <input
            type="color"
            value={s.color}
            onChange={(e) => config({ ...s, color: e.target.value })}
          />
        </label>
        <label>
          Tone
          <select
            value={s.tone}
            onChange={(e) => config({ ...s, tone: e.target.value })}
          >
            <option>Friendly</option>
            <option>Formal</option>
          </select>
        </label>
      </div>
      <label>
        Opening greeting for new chats
        <input
          maxLength={65}
          placeholder="Welcome!"
          value={s.greeting}
          onChange={(e) => config({ ...s, greeting: e.target.value })}
        />
      </label>
      {(["languages", "actions"] as const).map((key) => (
        <fieldset key={key}>
          <legend>
            {key === "languages" ? "Languages" : "Allowed actions"}
          </legend>
          {Object.entries(key === "languages" ? lang : kinds).map(([k, v]) => (
            <label key={k}>
              <input
                type="checkbox"
                checked={s[key].includes(k)}
                onChange={() => toggle(key, k)}
              />
              {v}
            </label>
          ))}
        </fieldset>
      ))}
      <label>
        Escalate after unclear replies
        <select
          value={s.handoff}
          onChange={(e) => config({ ...s, handoff: +e.target.value })}
        >
          {[1, 2, 3].map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
      </label>
      <div className="inline">
        <button className="btn primary">Save changes</button>
        <span role="status">{status}</span>
      </div>
    </form>
  );
}
