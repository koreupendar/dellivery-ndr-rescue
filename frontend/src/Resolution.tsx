import { useState, useEffect, useRef } from "react";
import { Detail, money } from "./api";

const options = {
  reattempt: "Reschedule",
  address: "Update address",
  "payment-mode": "Switch to prepaid",
  rto: "Cancel / return order",
  resolve: "Close without shipment changes",
};
const address = {
  line1: "House number and street",
  landmark: "Landmark",
  city: "City",
  pincode: "Pincode",
};

export function Resolution({
  c,
  busy,
  submit,
  close,
}: {
  c: Detail;
  busy: boolean;
  submit: (action: string, data: object) => void;
  close: () => void;
}) {
  const [kind, choose] = useState("");
  const [review, setReview] = useState<Record<string, string> | null>(null);
  const [approved, approve] = useState(false);
  const selector = useRef<HTMLSelectElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    if (review) heading.current?.focus();
    else selector.current?.focus();
  }, [review]);
  const title = options[kind as keyof typeof options];
  const payment = kind === "payment-mode";
  const manual = kind === "resolve";
  return (
    <section className="summary" aria-label="Resolve NDR">
      <div className="title">
        <h3 tabIndex={-1} ref={heading}>
          {review ? "Review resolution" : "Choose a resolution"}
        </h3>
        <button className="plain" disabled={busy} onClick={close}>
          Dismiss
        </button>
      </div>
      <form
        hidden={!!review}
        onSubmit={(e) => {
          e.preventDefault();
          setReview(
            Object.fromEntries(new FormData(e.currentTarget)) as Record<
              string,
              string
            >,
          );
          approve(false);
        }}
      >
        <fieldset disabled={busy} className="grid gap-3 mt-3">
          <select
            ref={selector}
            aria-label="Resolution action"
            required
            value={kind}
            onChange={(e) => choose(e.target.value)}
          >
            <option value="" disabled>
              Select an action
            </option>
            {Object.entries(options)
              .filter(
                ([k]) =>
                  k === "resolve" ||
                  ((c.settings.actions?.includes(k) ?? true) &&
                    (k !== "payment-mode" ||
                      (c.mode === "COD" && c.amount > 0))),
              )
              .map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
          </select>
          {kind === "reattempt" && (
            <>
              <select
                name="date"
                required
                aria-label="Delivery date"
                defaultValue=""
              >
                <option disabled value="">
                  Delivery date · IST
                </option>
                {c.days.map((d) => (
                  <option key={d}>{d}</option>
                ))}
              </select>
              <select
                name="slot"
                required
                aria-label="Delivery slot"
                defaultValue=""
              >
                <option value="" disabled>
                  Delivery slot
                </option>
                {["morning", "afternoon", "evening"].map((k) => (
                  <option key={k} value={k}>
                    {k[0].toUpperCase() + k.slice(1)}
                  </option>
                ))}
              </select>
            </>
          )}
          {kind === "rto" && (
            <select
              name="reason"
              required
              aria-label="Return reason"
              defaultValue=""
            >
              <option disabled value="">
                Return reason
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
          )}
          {kind === "address" &&
            Object.entries(address).map(([k, label]) => (
              <label key={k}>
                {label}
                <input
                  className="block w-full mt-1"
                  required
                  name={k}
                  defaultValue={k === "city" ? c.city : ""}
                  pattern={k === "pincode" ? "[1-9][0-9]{5}" : undefined}
                  maxLength={k === "pincode" ? 6 : 145}
                />
              </label>
            ))}
          {payment && (
            <p>
              Request a payment link for {money(c.amount)}. Payment will remain
              pending.
            </p>
          )}
          {manual && (
            <p>
              Only close the support case. No carrier update or rescue credit.
            </p>
          )}
          <button className="btn primary" disabled={!kind}>
            Review resolution
          </button>
        </fieldset>
      </form>
      {review && (
        <div className="grid gap-3 mt-3">
          <strong>
            {title} · {c.awb}
          </strong>
          {Object.entries(review).map(([k, v]) => (
            <div key={k} className="break-words">
              {address[k as keyof typeof address] || k} · {v}
            </div>
          ))}
          {payment && (
            <p>
              Request a payment link for {money(c.amount)}. This does not
              confirm payment.
            </p>
          )}
          {manual ? (
            <p>
              This closes the case without updating the carrier. It cannot be
              undone.
            </p>
          ) : (
            <>
              {c.responded && (
                <label className="flex gap-2 items-start">
                  <input
                    type="checkbox"
                    checked={approved}
                    disabled={busy}
                    onChange={(e) => approve(e.target.checked)}
                  />
                  The customer already approved these exact details in this
                  conversation.
                </label>
              )}
              <p>
                {approved
                  ? "Your confirmation will submit this change to the carrier and record your approval check."
                  : "The customer will review the proposal in chat before any shipment change."}
              </p>
            </>
          )}
          <div className="flex flex-wrap gap-2">
            <button
              disabled={busy}
              className="btn"
              onClick={() => setReview(null)}
            >
              Edit
            </button>
            <button
              disabled={busy}
              className="btn primary"
              onClick={() =>
                manual
                  ? submit("resolve", {})
                  : submit(approved ? "submit_approved" : "propose", {
                      kind,
                      fields: review,
                      customer_approved: approved,
                    })
              }
            >
              {manual
                ? "Confirm resolution"
                : approved
                  ? "Confirm and submit"
                  : "Ask customer to confirm"}
            </button>
          </div>
        </div>
      )}
    </section>
  );
}
