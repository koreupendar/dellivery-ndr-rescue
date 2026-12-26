import { useEffect, useRef, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  CheckCheck,
  CalendarDays,
  CreditCard,
  Headphones,
  MapPin,
  RotateCcw,
  Send,
  LockKeyhole,
  Truck,
  ShieldCheck,
} from "lucide-react";
import { api, clock, Detail, lang, open, Msg, money, states } from "./api";

export function Messages({
  items,
  staff = false,
  language = "en",
}: {
  items: Msg[];
  staff?: boolean;
  language?: string;
}) {
  const word = (k: string) =>
    labels[k]?.[Object.keys(lang).indexOf(language)] || k;
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (box.current) box.current.scrollTop = box.current.scrollHeight;
  }, [items.length]);
  return (
    <div
      className="messages"
      role="log"
      tabIndex={0}
      aria-label={word("Messages")}
      ref={box}
    >
      {items.map((m) => (
        <div
          key={m.id}
          className={
            "bubble " +
            ((staff ? m.role !== "customer" : m.role === "customer")
              ? "sent"
              : "received")
          }
        >
          <small>
            {m.role === "assistant"
              ? word("Rescue assistant")
              : m.role === "agent"
                ? word("Support agent")
                : staff
                  ? "Customer"
                  : word("You")}
          </small>
          {m.text}
          <span>
            {clock(m.at)}
            {m.role === "customer" && <CheckCheck size={14} />}
          </span>
        </div>
      ))}
      {!items.length && <p>{word("Conversation unavailable.")}</p>}
    </div>
  );
}
const labels: Record<string, string[]> = {
  Language: ["Language", "भाषा", "Bhasha", "மொழி"],
  Message: ["Message", "संदेश", "Message", "செய்தி"],
  send: ["Send message", "संदेश भेजें", "Message bhejein", "செய்தி அனுப்பு"],
  desk: [
    "Back to desk",
    "डेस्क पर लौटें",
    "Desk par lautein",
    "முகப்புக்குத் திரும்பு",
  ],
  COD: [
    "Cash on delivery",
    "डिलीवरी पर नकद",
    "Delivery par cash",
    "பெறும்போது பணம்",
  ],
  PREPAID: [
    "Prepaid",
    "भुगतान हो गया",
    "Payment ho gayi",
    "முன்பணம் செலுத்தப்பட்டது",
  ],
  PREPAID_PENDING: [
    "Payment pending",
    "भुगतान लंबित है",
    "Payment baaki hai",
    "கட்டணம் நிலுவையில் உள்ளது",
  ],
  opening: [
    "Opening your secure chat…",
    "सुरक्षित चैट खुल रही है…",
    "Secure chat khul rahi hai…",
    "பாதுகாப்பான உரையாடல் திறக்கிறது…",
  ],
  expired: [
    "This private link has expired. Ask delivery support for a fresh link.",
    "यह लिंक समाप्त हो गया है। सहायता टीम से नया लिंक माँगें।",
    "Yeh link expire ho gaya. Support se naya link maangein.",
    "இந்த இணைப்பு காலாவதியானது. உதவிக் குழுவிடம் புதிய இணைப்பைக் கேளுங்கள்.",
  ],
  changed: [
    "The request changed. Review the latest message.",
    "अनुरोध बदल गया। नया संदेश पढ़ें।",
    "Request badal gayi. Naya message dekhein.",
    "கோரிக்கை மாறியுள்ளது. சமீபத்திய செய்தியைப் பாருங்கள்.",
  ],
  retry: [
    "Unable to verify the update. Check the latest message before trying again.",
    "बदलाव की पुष्टि नहीं हुई। फिर कोशिश करने से पहले नया संदेश पढ़ें।",
    "Update verify nahi hua. Dobara koshish se pehle naya message dekhein.",
    "மாற்றத்தைச் சரிபார்க்க முடியவில்லை. மீண்டும் முயலும் முன் சமீபத்திய செய்தியைப் பாருங்கள்.",
  ],
  wait: [
    "Please wait a minute and try again.",
    "एक मिनट बाद फिर कोशिश करें।",
    "Ek minute baad phir koshish karein.",
    "ஒரு நிமிடம் கழித்து மீண்டும் முயலுங்கள்.",
  ],
  Messages: ["Messages", "संदेश", "Messages", "செய்திகள்"],
  "Rescue assistant": [
    "Rescue assistant",
    "डिलीवरी सहायक",
    "Delivery sahayak",
    "விநியோக உதவியாளர்",
  ],
  "Support agent": [
    "Support agent",
    "सहायता अधिकारी",
    "Support agent",
    "ஆதரவு முகவர்",
  ],
  You: ["You", "आप", "Aap", "நீங்கள்"],
  "Conversation unavailable.": [
    "Conversation unavailable.",
    "बातचीत उपलब्ध नहीं है।",
    "Chat uplabdh nahi hai.",
    "உரையாடல் கிடைக்கவில்லை.",
  ],
  simulated: [
    "Simulated delivery",
    "डेमो डिलीवरी",
    "Demo delivery",
    "மாதிரி விநியோகம்",
  ],
  support: [
    "Delivery support",
    "डिलीवरी सहायता",
    "Delivery madad",
    "விநியோக உதவி",
  ],
  web: ["Web chat", "वेब चैट", "Web chat", "இணைய உரையாடல்"],
  resolved: ["Resolved", "हल हुआ", "Hal ho gaya", "தீர்வு கிடைத்தது"],
  closed: ["Closed", "बंद", "Band", "முடிந்தது"],
  opted_out: ["Opted out", "संदेश बंद", "Messages band", "செய்திகள் நிறுத்தப்பட்டன"],
  payment_pending: [
    "Payment pending",
    "भुगतान लंबित है",
    "Payment baaki hai",
    "கட்டணம் நிலுவையில் உள்ளது",
  ],
  processing: [
    "Processing",
    "जाँच जारी है",
    "Check kar rahe hain",
    "சரிபார்க்கிறோம்",
  ],
  safe: [
    "Never share an OTP or UPI PIN.",
    "OTP या UPI PIN साझा न करें।",
    "OTP ya UPI PIN share na karein.",
    "OTP அல்லது UPI PIN பகிர வேண்டாம்.",
  ],
  stop: [
    "Type STOP to opt out.",
    "संदेश बंद करने के लिए STOP लिखें।",
    "Messages rokne ke liye STOP likhein.",
    "நிறுத்த STOP என எழுதவும்.",
  ],
  opt: ["Opt out", "संदेश बंद करें", "Messages band karein", "நிறுத்து"],
  checking: [
    "Checking with the courier…",
    "कूरियर से जाँच जारी है…",
    "Courier se check kar rahe hain…",
    "கூரியருடன் சரிபார்க்கிறோம்…",
  ],
  help: [
    "Support requested · Automation paused",
    "सहायता अनुरोध भेजा गया · बॉट रुका है",
    "Support maanga hai · Bot ruka hai",
    "உதவி கோரப்பட்டது · தானியக்கம் நிறுத்தப்பட்டது",
  ],
  reattempt: ["Reschedule", "समय बदलें", "Time badlein", "நேரம் மாற்று"],
  address: ["Update address", "पता बदलें", "Address badlein", "முகவரி மாற்று"],
  "payment-mode": [
    "Pay online",
    "ऑनलाइन भुगतान",
    "Online pay karein",
    "ஆன்லைனில் செலுத்து",
  ],
  rto: ["Return order", "वापस भेजें", "Wapas bhejein", "திருப்பி அனுப்பு"],
  human: ["Talk to support", "सहायता लें", "Support se baat", "உதவி"],
  confirm: ["Yes, confirm", "हाँ, पुष्टि करें", "Haan, confirm", "ஆம், உறுதி"],
  cancel: ["Cancel", "रद्द करें", "Cancel karein", "ரத்து"],
  morning: ["Morning", "सुबह", "Subah", "காலை"],
  afternoon: ["Afternoon", "दोपहर", "Dopahar", "மதியம்"],
  evening: ["Evening", "शाम", "Shaam", "மாலை"],
  type: ["Type a message", "संदेश लिखें", "Message likhein", "செய்தி அனுப்பவும்"],
  line1: [
    "House number and street",
    "मकान नंबर और सड़क",
    "House number aur street",
    "வீட்டு எண், தெரு",
  ],
  landmark: ["Landmark", "लैंडमार्क", "Landmark", "அடையாளம்"],
  city: ["City", "शहर", "Shehar", "நகரம்"],
  pincode: ["Pincode", "पिनकोड", "Pincode", "அஞ்சல் குறியீடு"],
  "No longer needed": [
    "No longer needed",
    "अब ज़रूरत नहीं",
    "Ab nahi chahiye",
    "இனி தேவையில்லை",
  ],
  "Not ordered": [
    "Not ordered",
    "ऑर्डर नहीं किया",
    "Order nahi kiya",
    "ஆர்டர் செய்யவில்லை",
  ],
  "Delivery delay": [
    "Delivery delay",
    "डिलीवरी में देरी",
    "Delivery late hai",
    "டெலிவரி தாமதம்",
  ],
  "Payment issue": [
    "Payment issue",
    "भुगतान समस्या",
    "Payment problem",
    "கட்டண சிக்கல்",
  ],
  Other: ["Other", "अन्य", "Aur wajah", "மற்றவை"],
  "Prefer not to say": [
    "Prefer not to say",
    "बताना नहीं चाहते",
    "Nahi batana",
    "கூற விருப்பமில்லை",
  ],
  Back: ["Back", "वापस", "Wapas", "பின்"],
  save: [
    "Check address",
    "पता जाँचें",
    "Address check karein",
    "முகவரியைச் சரிபார்",
  ],
};
const icons: Record<string, typeof MapPin> = {
  reattempt: CalendarDays,
  address: MapPin,
  "payment-mode": CreditCard,
  rto: RotateCcw,
  human: Headphones,
};
export function Chat({
  id,
  token,
  back,
}: {
  id: string;
  token: string;
  back?: () => void;
}) {
  const [c, set] = useState<Detail>(),
    [text, write] = useState(""),
    [busy, wait] = useState(false),
    [error, warn] = useState(""),
    [refusing, refuse] = useState(false);
  const path = "/api/cases/" + id;
  const [lastLang, remember] = useState(
    () =>
      sessionStorage.getItem("chat-lang") || navigator.language.split("-")[0],
  );
  const language = c?.lang || lastLang;
  const l = (k: string) =>
    labels[k]?.[Object.keys(lang).indexOf(language)] || labels[k]?.[0] || k;
  const htmlLang = language === "hinglish" ? "hi-Latn" : language;
  useEffect(() => {
    if (c?.lang) {
      remember(c.lang);
      sessionStorage.setItem("chat-lang", c.lang);
    }
  }, [c?.lang]);
  const problem = error.includes("changed")
    ? l("changed")
    : error.includes("wait")
      ? l("wait")
      : l("retry");
  useEffect(() => {
    let live = true;
    const reload = () =>
      api<Detail>(path, token)
        .then((v) => {
          if (live) {
            set((x) => (x && x.version > v.version ? x : v));
            warn((old) => (old === "Session expired" ? old : ""));
          }
        })
        .catch((e) => {
          if (live) {
            warn(e.message);
            if (e.message === "Session expired") {
              clearInterval(timer);
              set(undefined);
              if (!back) sessionStorage.removeItem("customer-session");
            }
          }
        });
    reload();
    let timer = setInterval(() => {
      if (!document.hidden) reload();
    }, 7000);
    return () => {
      live = false;
      clearInterval(timer);
    };
  }, [path, token, !!back]);
  if (error === "Session expired")
    return (
      <main lang={htmlLang} className="center" role="alert">
        {l("expired")}
        {back && (
          <button className="btn" onClick={back}>
            {l("desk")}
          </button>
        )}
      </main>
    );
  if (!c)
    return (
      <main lang={htmlLang} role="status" className="center">
        {error ? problem : l("opening")}
      </main>
    );

  async function send(
    message: string,
    choice = "",
    fields?: Record<string, string>,
    newLang = "",
  ) {
    if (!c || !message.trim() || busy) return;
    wait(true);
    warn("");
    try {
      const v = await api<Detail>(path + "/messages", token, {
        text: message,
        choice,
        lang: newLang,
        fields,
        version: c.version,
        nonce: c.pending.nonce || "",
        request_id: crypto.randomUUID(),
      });
      set(v);
      write("");
      refuse(false);
    } catch (e) {
      if ((e as Error).message === "Session expired" && !back)
        sessionStorage.removeItem("customer-session");
      warn((e as Error).message);
      api<Detail>(path, token)
        .then(set)
        .catch(() => {});
    } finally {
      wait(false);
    }
  }
  const first =
    (
      {
        ADDRESS_ISSUE: "address",
        COD_NOT_READY: "payment-mode",
        CUSTOMER_REFUSED: "rto",
      } as Record<string, string>
    )[c.reason] || "reattempt";
  const allowed = c.settings.actions || Object.keys(icons).slice(0, 4);
  const order = [...new Set([first, ...allowed, "human"])].filter(
    (k) =>
      (k === "human" || allowed.includes(k)) &&
      (k !== "payment-mode" || c.mode === "COD"),
  );
  const finished = !open(c),
    pending = ["pending", "uncertain"].includes(c.state);
  const quick = (k: string) => {
    const I = icons[k];
    return (
      <button
        key={k}
        disabled={busy}
        onClick={() => (k === "rto" ? refuse(true) : send(l(k), k))}
      >
        {I && <I size={16} />}
        {l(k)}
      </button>
    );
  };
  return (
    <main
      className="chat-screen"
      lang={c.lang === "hinglish" ? "hi-Latn" : c.lang}
    >
      <section
        className="chat"
        style={
          { "--brand": c.settings.color || "#12654d" } as React.CSSProperties
        }
      >
        <header>
          {back && (
            <button aria-label={l("desk")} onClick={back}>
              <ArrowLeft />
            </button>
          )}
          <div className="chatmark">
            {c.settings.image ? (
              <img width={40} height={40} alt="" src={c.settings.image} />
            ) : (
              c.settings.logo || <Truck size={24} />
            )}
          </div>
          <div className="grow">
            <h3 role="heading" aria-level={1}>
              {c.brand}
            </h3>
            <small>
              {l(c.demo ? "simulated" : "support")} · {l("web")}
            </small>
          </div>
          <select
            aria-label={l("Language")}
            value={c.lang}
            disabled={busy || finished || pending || c.state === "human"}
            onChange={(e) =>
              send(e.target.value, "language", undefined, e.target.value)
            }
          >
            {(c.settings.languages || Object.keys(lang)).map((k) => (
              <option value={k} key={k}>
                {lang[k]}
              </option>
            ))}
          </select>
        </header>
        <div className="shipment">
          <span>{c.awb}</span>
          <span>
            {l(c.mode)} · {money(c.amount)}
          </span>
        </div>
        <Messages items={c.messages} language={c.lang} />
        {error && (
          <p className="error" role="alert">
            {problem}
          </p>
        )}
        {busy && (
          <div className="typing" role="status" aria-label={l("processing")}>
            •••
          </div>
        )}
        {finished ? (
          <div className="closure">
            <ShieldCheck size={18} />
            {labels[c.state] ? l(c.state) : states[c.state]}
            {c.outcome === "address" && allowed.includes("reattempt") && (
              <button
                className="btn"
                disabled={busy}
                onClick={() => send(l("reattempt"), "reattempt")}
              >
                {l("reattempt")}
              </button>
            )}
            {c.state !== "opted_out" && (
              <button
                className="plain"
                disabled={busy}
                onClick={() => send("STOP")}
              >
                {l("opt")}
              </button>
            )}
          </div>
        ) : (
          <>
            <div className="choices">
              {c.state === "human" ? (
                <span className="inline">
                  <Headphones size={16} /> {l("help")}
                </span>
              ) : pending ? (
                <span role="status">{l("checking")}</span>
              ) : refusing ? (
                <>
                  {[
                    "No longer needed",
                    "Not ordered",
                    "Delivery delay",
                    "Payment issue",
                    "Other",
                    "Prefer not to say",
                  ].map((r) => (
                    <button
                      key={r}
                      onClick={() =>
                        send(l("rto") + " · " + l(r), "rto", { reason: r })
                      }
                    >
                      {l(r)}
                    </button>
                  ))}
                  <button onClick={() => refuse(false)}>{l("Back")}</button>
                </>
              ) : c.state === "confirmation" ? (
                <>
                  {quick("confirm")}
                  {quick("cancel")}
                </>
              ) : c.state === "address" ? (
                <form
                  className="address"
                  key={c.version}
                  onSubmit={(e) => {
                    e.preventDefault();
                    send(
                      l("save"),
                      "address",
                      Object.fromEntries(
                        new FormData(e.currentTarget),
                      ) as Record<string, string>,
                    );
                  }}
                >
                  {["line1", "landmark", "city", "pincode"].map((k) => (
                    <input
                      required
                      name={k}
                      key={k}
                      maxLength={k === "pincode" ? 6 : 145}
                      aria-label={l(k)}
                      placeholder={l(k)}
                      defaultValue={
                        c.pending.data?.[k] || (k === "city" ? c.city : "")
                      }
                      inputMode={k === "pincode" ? "numeric" : "text"}
                      pattern={k === "pincode" ? "[0-9]{6}" : undefined}
                    />
                  ))}
                  <button disabled={busy}>
                    {l("save")}
                    <ArrowRight size={16} />
                  </button>
                  <button
                    type="button"
                    onClick={() => send(l("cancel"), "cancel")}
                  >
                    {l("cancel")}
                  </button>
                </form>
              ) : c.state === "date" ? (
                c.days.map((d) => (
                  <button
                    disabled={busy}
                    key={d}
                    onClick={() => send(d, "reattempt")}
                  >
                    {new Date(d + "T12:00:00+05:30").toLocaleDateString(
                      c.lang === "hi"
                        ? "hi-IN"
                        : c.lang === "ta"
                          ? "ta-IN"
                          : "en-IN",
                      {
                        day: "numeric",
                        month: "short",
                        weekday: "short",
                        timeZone: "Asia/Kolkata",
                      },
                    )}
                  </button>
                ))
              ) : c.state === "slot" ? (
                ["morning", "afternoon", "evening"].map((k) => (
                  <button
                    key={k}
                    disabled={busy}
                    onClick={() => send(l(k), "reattempt")}
                  >
                    {l(k)}
                  </button>
                ))
              ) : (
                order.map(quick)
              )}
            </div>
            <form
              className="composer"
              onSubmit={(e) => {
                e.preventDefault();
                send(text);
              }}
            >
              <input
                maxLength={750}
                value={text}
                onChange={(e) => write(e.target.value)}
                aria-label={l("Message")}
                placeholder={l("type")}
              />
              <button aria-label={l("send")} disabled={busy || !text.trim()}>
                <Send size={19} />
              </button>
            </form>
          </>
        )}
        <footer>
          <LockKeyhole size={12} /> {l("safe")} {finished ? "" : l("stop")}
        </footer>
      </section>
    </main>
  );
}
