# Cost and availability

The release used Vercel Hobby, an existing Supabase Free project, GitHub and a Railway trial. At inspection, Railway reported a current bill of USD 0, no paid plan and USD 5 of trial credit. Early usage reports can lag. No payment method was added and no paid plan or telephony was enabled. The 25 December Railway check showed USD 0.05 usage covered by credits and USD 0.00 due.

The [Railway plan guide](https://docs.railway.com/pricing/free-plan) describes a time-limited trial and idle sleeping on the free tier. A 30-day trial starting on 24 December cannot by itself guarantee continuous service through 31 January. Review usage, plan eligibility and service availability before the trial expires. A change requiring money needs owner approval. The container is portable, but no second host has been provisioned.

The project owner confirmed a free-only Gemini project. The deployed API limits model calls to 20 per rolling day, including at most two demo previews, with a USD 0 allocation. Standalone benchmark runs are separate. The application cannot inspect or enforce provider-side billing settings. Reservations are not invoices. Check provider-specific price and privacy terms before choosing a model. There is no automatic paid fallback.

Freight at risk uses the client's ₹150–200 per return. A schedule, correction or prepaid request is insufficient evidence of a successful delivery. Cost per rescued shipment and realized savings remain unknown. When delivery outcomes are available, divide attributable costs by verified incremental recoveries against a mature comparison cohort and compare with the ₹10 discussion point.

## Calculator

In Analytics, choose the date range and enter the INR cost of that cohort and the independently verified count of incremental rescues. The result is total INR divided by that count. The form rejects zero denominators, negative spend and counts exceeding distinct shipments. It clears on range changes. The sandbox does not populate either input. The action-based rescue percentage is a separate operational measure.

## Free hosting contingency

Before the 30-day Railway trial ends, review [free plan limits](https://docs.railway.com/pricing/free-plan) and the current workspace balance. A sleeping service cannot guarantee reminder timing. If the service stops, pause outreach, keep the desk informed, and use an approved compatible container host with TLS connectivity to the existing PostgreSQL instance. Start the same pinned Docker release with workers disabled. Verify health, the public frontend proxy, API authorization and case count. Stop the previous worker before enabling one replacement worker. Update the Vercel API and health destinations, public callback and registration. Check missed events by polling and reconcile uncertain writes before opening customer traffic. There is no automatic paid failover or artificial keep-alive.
