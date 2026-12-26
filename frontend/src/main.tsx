import { useState, useEffect, useCallback, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  LayoutDashboard,
  Inbox,
  ChartNoAxesCombined,
  Store,
  Headphones,
  LogOut,
  Menu,
  ChevronRight,
  PanelLeft,
  Bell,
  CalendarDays,
  ArrowRight,
  ArrowDownToLine,
  ShieldCheck,
  RefreshCw,
  CheckCheck,
  PackageCheck,
  MapPin,
  ArrowUpRight,
} from "lucide-react";
import "@fontsource-variable/inter";
import "./style.css";
import "./mobile.css";
import { Desk, loadDesk, api, supa, Row, reason, states, dateKey } from "./api";
import { watchDesk } from "./realtime";
import { Cards, Charts, Analytics } from "./Overview";
import { Queue, Brands, Drawer } from "./Desk";
import { Chat } from "./Chat";

function Logo() {
  return (
    <div className="logo">
      <img alt="" src="/mark.svg" />
      Rescue<span>by Dellivery</span>
    </div>
  );
}
function Login({ enter }: { enter: (t: string) => void }) {
  const [mode, tab] = useState("code"),
    [error, warn] = useState(""),
    [busy, wait] = useState("");
  async function login(mode: string, f?: FormData) {
    wait(mode);
    warn("");
    try {
      if (mode === "staff") {
        if (!supa)
          throw new Error("Staff login needs a configured Supabase project.");
        const { data, error } = await supa.auth.signInWithPassword({
          email: String(f?.get("email")),
          password: String(f?.get("password")),
        });
        if (error || !data.session)
          throw new Error("Please check your staff credentials.");
        enter(data.session.access_token);
      } else
        enter(
          (
            await api<{ token: string }>(
              mode === "demo" ? "/api/demo" : "/api/session",
              "",
              mode === "demo" ? {} : { code: f?.get("code") },
            )
          ).token,
        );
    } catch (e) {
      warn((e as Error).message);
    } finally {
      wait("");
    }
  }
  return (
    <div className="login">
      <div className="intro">
        <Logo />
        <div className="intro-copy">
          <div className="eyebrow">
            <i /> DELIVERY OPERATIONS
          </div>
          <h1>
            Give every delivery
            <br />a <em>second chance.</em>
          </h1>
          <p>
            Recover missed deliveries, coordinate with customers and track every
            courier update in one place.
          </p>
          <div className="sample">
            <div className="journey">
              <div>
                <PackageCheck size={23} />
              </div>
              <div className="dashes" />
              <div>
                <MapPin size={23} />
              </div>
            </div>
            <div className="shipment">
              <strong>Delivery rescheduled</strong>
              <CheckCheck size={18} />
            </div>
            <span>Tomorrow · Morning</span>
          </div>
        </div>
        <small>
          Web chat &nbsp; / &nbsp; Four languages &nbsp; / &nbsp; Verified
          courier actions
        </small>
      </div>
      <main>
        <div className="login-panel">
          <div className="eyebrow">NDR RESCUE</div>
          <h2>Open your workspace</h2>
          <p>
            Use the operations desk or try the customer experience with sample
            shipments.
          </p>
          <button
            className="btn primary wide"
            onClick={() => login("demo")}
            disabled={!!busy}
          >
            {busy === "demo" ? "Opening demo…" : "Explore demo"}
            <ArrowRight size={18} />
          </button>
          <div className="separator">or sign in</div>
          <div className="seg">
            {["code", "staff"].map((k) => (
              <button
                key={k}
                className={mode === k ? "on" : ""}
                onClick={() => {
                  tab(k);
                  warn("");
                }}
              >
                {k === "code" ? "Judge access" : "Staff login"}
              </button>
            ))}
          </div>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              login(mode, new FormData(e.currentTarget));
            }}
            key={mode}
          >
            {mode === "staff" && (
              <label>
                Work email
                <input
                  required
                  name="email"
                  type="email"
                  autoComplete="username"
                />
              </label>
            )}
            <label>
              {mode === "code" ? "Access code" : "Password"}
              <input
                autoComplete="current-password"
                required
                name={mode === "code" ? "code" : "password"}
                type="password"
                placeholder={
                  mode === "code" ? "Enter your private code" : "Password"
                }
              />
            </label>
            {error && (
              <p role="alert" className="error">
                {error}
              </p>
            )}
            <button disabled={!!busy} className="btn wide">
              {busy && busy !== "demo" ? "Signing in…" : "Sign in"}
              <ArrowUpRight size={17} />
            </button>
          </form>
          <div className="secure">
            <ShieldCheck size={15} /> Demo data is isolated from live shipments.
          </div>
        </div>
      </main>
    </div>
  );
}
const sections = [
  "Overview",
  "Case queue",
  "Escalations",
  "Analytics",
  "Brands",
];
const icons = [LayoutDashboard, Inbox, Headphones, ChartNoAxesCombined, Store];
function download(rows: Row[]) {
  const csv = [
    [
      "AWB",
      "Brand",
      "Reason",
      "State",
      "Language",
      "Outcome",
      "Last activity UTC",
    ],
    ...rows.map((x) => [
      x.awb,
      x.brand,
      reason[x.reason],
      states[x.state],
      x.lang,
      x.outcome,
      new Date(x.updated * 1000).toISOString(),
    ]),
  ]
    .map((a) =>
      a
        .map(
          (v) =>
            '"' +
            String(v ?? "")
              .replace(/^([=+@-])/, "'$1")
              .replaceAll('"', '""') +
            '"',
        )
        .join(","),
    )
    .join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  a.download = "recovery-" + dateKey(Date.now()) + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 500);
}
function Workspace({ token, exit }: { token: string; exit: () => void }) {
  const [desk, set] = useState<Desk>(),
    [index, view] = useState(0),
    [selected, choose] = useState(""),
    [preview, chat] = useState(""),
    [menu, show] = useState(false),
    [error, warn] = useState(""),
    [filter, change] = useState("all"),
    [n, period] = useState(7),
    [collapsed, mini] = useState(false),
    [sync, spin] = useState(false);
  const cache = useRef<{ token: string; desk: Desk; at: number } | null>(null);
  const seq = useRef(0);
  const reload = useCallback(async () => {
    const id = ++seq.current;
    const prev = cache.current;
    try {
      const v = await loadDesk(
        token,
        prev?.token === token && Date.now() - prev.at < 60000
          ? prev.desk
          : undefined,
      );
      if (id !== seq.current) return;
      cache.current = {
        token,
        desk: v,
        at: v.unchanged && prev ? prev.at : Date.now(),
      };
      set(v);
      warn("");
    } catch (e) {
      if (id !== seq.current) return;
      if ((e as Error).message === "Session expired") {
        cache.current = null;
        set(undefined);
        choose("");
        chat("");
      }
      warn((e as Error).message);
    } finally {
      if (id === seq.current) spin(false);
    }
  }, [token]);
  useEffect(() => {
    reload();
    let timer = setInterval(() => {
      if (!document.hidden) reload();
    }, 20000);
    return () => clearInterval(timer);
  }, [reload]);
  const tenant = desk?.tenant;
  const [feed, status] = useState("Polling");
  const [revision, refreshCase] = useState(0);
  useEffect(() => {
    status("Polling");
    if (
      !supa ||
      !tenant ||
      desk?.demo ||
      !["admin", "agent"].includes(desk?.role || "")
    )
      return;
    return watchDesk(supa, tenant, token, status, () => {
      refreshCase((v) => v + 1);
      void reload();
    });
  }, [tenant, desk?.demo, desk?.role, token, reload]);
  if (!desk)
    return (
      <div className="center">
        {error || "Loading your workspace…"}
        {error && (
          <button onClick={exit} className="btn">
            Sign out
          </button>
        )}
      </div>
    );
  const go = (key: string) => {
    change(key);
    view(1);
    show(false);
    window.scrollTo(0, 0);
  };
  const nav = (i: number) => {
    view(i);
    change(i === 2 ? "human" : "all");
    show(false);
    window.scrollTo(0, 0);
  };
  const rows = desk.rows.filter(
    (x) => dateKey(x.failed * 1000) >= dateKey(Date.now() - 86400000 * (n - 1)),
  );
  const alerts = desk.rows.filter((x) => x.state === "human").length;
  if (preview)
    return (
      <Chat
        token={preview}
        id={selected}
        back={() => {
          chat("");
          reload();
        }}
      />
    );
  return (
    <div
      className={
        "shell " + (menu ? "mobile " : "") + (collapsed ? "short" : "")
      }
    >
      {menu && (
        <button
          aria-label="Close navigation"
          className="shade"
          onClick={() => show(false)}
        />
      )}
      <aside>
        <Logo />
        <div className="caption">Workspace</div>
        <nav>
          {sections.map((title, i) => {
            const Icon = icons[i];
            if (i === 4 && desk.role !== "admin") return null;
            return (
              <button
                title={title}
                onClick={() => nav(i)}
                key={i}
                className={index === i ? "active" : ""}
              >
                <Icon size={19} />
                <span>{title}</span>
                {i === 2 && alerts > 0 && <b>{alerts}</b>}
              </button>
            );
          })}
        </nav>
        <div className="side-bottom">
          <div className="footnote">
            <div>
              <i /> {desk.demo ? "Demo workspace" : "TMS sandbox"}
            </div>
            <p>
              {desk.demo
                ? "Simulated shipments and carrier responses."
                : "Live sandbox events and write-back."}
            </p>
          </div>
          {desk.staff_session && supa && (
            <button
              className="all-devices"
              onClick={async () => {
                if (
                  !window.confirm(
                    "Sign out of every device for this staff account?",
                  )
                )
                  return;
                try {
                  const { error } = await supa!.auth.signOut({
                    scope: "global",
                  });
                  if (error) throw error;
                } catch {
                  warn(
                    "Could not confirm sign-out on other devices. Please retry.",
                  );
                }
              }}
            >
              Sign out on all devices
            </button>
          )}
          <div className="who">
            <b>{desk.demo ? "DM" : "OP"}</b>
            <div>
              <strong>{desk.demo ? "Demo user" : "Operations"}</strong>
              <small>
                {desk.role === "admin"
                  ? "Administrator"
                  : desk.role === "agent"
                    ? "Desk agent"
                    : "Brand manager"}
              </small>
            </div>
            <button aria-label="Sign out" title="Sign out" onClick={exit}>
              <LogOut size={17} />
            </button>
          </div>
        </div>
      </aside>
      <div className="workspace">
        <header className="top">
          <div className="crumb">
            <button
              aria-label="Toggle sidebar"
              onClick={() => {
                if (innerWidth < 901) show(!menu);
                else mini(!collapsed);
              }}
            >
              <PanelLeft size={18} />
              <Menu size={19} />
            </button>
            <span>Operations</span>
            <ChevronRight size={14} />
            <strong>{sections[index]}</strong>
          </div>
          <div className="inline right">
            <span className="live">
              <i />
              {desk.demo
                ? "Demo data"
                : feed === "Polling"
                  ? "Live sandbox"
                  : feed}
            </span>
            <button
              title="Refresh"
              aria-label="Refresh"
              onClick={() => {
                spin(true);
                reload();
              }}
            >
              <RefreshCw size={17} className={sync ? "animate-spin" : ""} />
            </button>
            <button aria-label="View escalations" onClick={() => nav(2)}>
              <Bell size={18} />
              {!!alerts && <i />}
            </button>
          </div>
        </header>
        <main>
          {error && (
            <p className="error">
              {error}
              <button onClick={exit}>Sign out</button>
            </p>
          )}
          <div className="heading">
            <div>
              <h1>
                {
                  [
                    "Recovery overview",
                    "Case queue",
                    "Escalations",
                    "Recovery analytics",
                    "Brand settings",
                  ][index]
                }
              </h1>
              <p>
                {
                  [
                    "Track failed deliveries and follow up on open cases.",
                    "Find a shipment and manage its conversation.",
                    "Review conversations that need human support.",
                    "Review outcomes, response times and operating costs.",
                    "Manage customer-facing options for each brand.",
                  ][index]
                }
              </p>
            </div>
            {(index === 0 || index === 3) && (
              <div className="tools">
                <label className="inline">
                  <CalendarDays size={16} />
                  <select
                    aria-label="Date range"
                    value={n}
                    onChange={(e) => period(+e.target.value)}
                  >
                    {[7, 14, 30].map((x) => (
                      <option key={x} value={x}>
                        Last {x} days
                      </option>
                    ))}
                  </select>
                </label>
                <button className="btn primary" onClick={() => download(rows)}>
                  <ArrowDownToLine size={16} />
                  Export
                </button>
              </div>
            )}
          </div>
          {index === 0 && (
            <>
              <Cards rows={rows} n={n} go={go} />
              <Charts rows={rows} n={n} />
              <Queue compact rows={rows} filter="all" go={go} choose={choose} />
            </>
          )}
          {(index === 1 || index === 2) && (
            <Queue
              key={index + filter}
              rows={
                index === 2
                  ? desk.rows.filter((x) => x.state === "human")
                  : desk.rows
              }
              filter={filter}
              go={go}
              choose={choose}
            />
          )}
          {index === 3 && (
            <Analytics
              key={n}
              token={token}
              reload={reload}
              desk={desk}
              rows={rows}
              n={n}
            />
          )}
          {index === 4 && (
            <Brands brands={desk.brands} token={token} reload={reload} />
          )}
        </main>
      </div>
      {selected && (
        <Drawer
          id={selected}
          revision={revision}
          token={token}
          role={desk.role}
          close={() => {
            choose("");
            reload();
          }}
          preview={chat}
          reload={reload}
        />
      )}
    </div>
  );
}
const fragment = location.hash.split("/");
if (fragment[0] === "#chat" && fragment.length === 3) {
  sessionStorage.setItem("customer-session", JSON.stringify(fragment.slice(1)));
  history.replaceState({}, "", location.pathname + "?customer");
}
function App() {
  const [token, session] = useState(
    sessionStorage.getItem("rescue-session") || "",
  );
  const [leaving, setLeaving] = useState(false);
  const [logoutWarning, setWarning] = useState(false);
  function enter(t: string) {
    if (t) setWarning(false);
    sessionStorage.setItem("rescue-session", t);
    session(t);
  }
  useEffect(() => {
    const handler = supa?.auth.onAuthStateChange((event, s) => {
      if (
        (event === "TOKEN_REFRESHED" || event === "INITIAL_SESSION") &&
        s &&
        sessionStorage.getItem("rescue-session")
      )
        enter(s.access_token);
      if (event === "SIGNED_OUT") enter("");
    });
    return () => handler?.data.subscription.unsubscribe();
  }, []);
  if (location.search === "?customer") {
    const [id, access] = JSON.parse(
      sessionStorage.getItem("customer-session") || "[]",
    );
    return id ? (
      <Chat id={id} token={access} />
    ) : (
      <div className="center">
        {(
          {
            hi: "अपना निजी चैट लिंक फिर से खोलें।",
            ta: "உங்கள் தனிப்பட்ட இணைப்பை மீண்டும் திறக்கவும்.",
            hinglish: "Apna private chat link phir se kholein.",
          } as Record<string, string>
        )[sessionStorage.getItem("chat-lang") || ""] ||
          "Open your private chat link again."}
      </div>
    );
  }
  if (leaving)
    return (
      <main className="center" role="status">
        Signing out…
      </main>
    );
  return token ? (
    <Workspace
      token={token}
      exit={async () => {
        setLeaving(true);
        enter("");
        let failed = false;
        try {
          await api("/api/logout", token, {});
        } catch {
          failed = true;
        }
        try {
          const result = await supa?.auth.signOut({ scope: "local" });
          if (result?.error) failed = true;
        } catch {
          failed = true;
        } finally {
          sessionStorage.removeItem("rescue-staff");
          setWarning(failed);
          setLeaving(false);
        }
      }}
    />
  ) : (
    <>
      {logoutWarning && (
        <p className="error" role="alert">
          Local session cleared. Server sign-out could not be confirmed. If
          needed, sign in again and use Sign out on all devices.
        </p>
      )}
      <Login enter={enter} />
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
