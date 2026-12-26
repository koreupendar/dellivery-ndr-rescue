# Follow-up verification · 26 December 2026

The hosted Gemini preview produced reattempt using 349 tokens. Direct synthetic calls to Gemini 3.1 and 3.5 Flash-Lite returned the expected intent. The backup returned a transient 503 before a separate successful retry. The rolling application budget held three calls at inspection, including one preview. These counters are distinct from Google account quotas. OpenRouter returned rate limits on GLM 5.3 and Gemma 31B and a timeout on Flint. Gemini remains the enabled provider.

Fresh disposable carrier registration succeeded after earlier provisioning errors. The local agent API used one new test account and five synthetic records. A separate carrier read verified every result. This complements the earlier deployed browser checks with simulated shipments.

| Agent decision | Desk | Carrier evidence |
|---|---|---|
| New date and slot | Resolved | REATTEMPT_SCHEDULED, requested date and morning slot |
| Correct address | Resolved | All four address fields matched, shipment remained NDR |
| Request prepaid | Payment pending | PREPAID_PENDING |
| Return wrong product | Resolved | RTO_CONFIRMED |
| Support-only closure | Resolved | No action created, original NDR and COD unchanged |

Three earlier pilot jobs returned conflicts. Read-only carrier checks showed opt-out on all three shipments. No pilot action was retried or edited. Subsequent dispatches encountering a carrier opt-out suppress local contact and avoid additional carrier writes.

The synthetic recovery drill wrote an encrypted archive and stopped the source before initializing an independent local PostgreSQL cluster. It verified 302 rows across 11 application tables and rotated and restored 198 encrypted fields. This test excludes Supabase Auth and actual hosted backups.

# Free-tier verification · 26 December 2026

The latest local checks passed 92 backend tests, eight client unit tests and nine Chromium scenarios. The offline replay matched 300 outcomes and 359 extracted fields without any remote inference. A second replay verified the separate report path for [private grading](BLIND_REVIEW.md). Automated accessibility checks use axe against login, overview, analytics, brands, queue, drawer, mobile chat and the address form. Lower contrast on five views was corrected.

The ten-minute synthetic endurance test returned 28 ms median and 63 ms p95 on 1,200 desk reads with four concurrent clients. It also processed 300 polls and 300 callbacks. Run `python -m scripts.endurance --cycles 300` from backend. The optional `python -m scripts.lost_ack_browser` check uses the local frontend build and Chromium. Its offline carrier saves each change, verifies stable keys across repeated writes and returns HTTP 500 to exercise reconciliation on all five outcomes.

The hosted application database temporarily copied 12 tables including 2,057 cases across workspaces and 4,235 messages. Contents matched, with no dead jobs, overdue workspaces or overdue messages in closed cases at inspection. The pilot queue contained 2,004 cases. The security advisor still flagged leaked-password screening as disabled. These checks are distinct from a durable backup.

# Previous releases

# Extended release checks

[Release 9383f32](https://github.com/koreupendar/dellivery-ndr-rescue/actions/runs/51769778813) passed GitHub Actions, including the Docker build. Local checks passed 69 backend tests, six frontend tests, seven local browser scenarios and the 300-case offline replay. All seven hosted demo journeys passed. The live worker and database health flags were true after deployment. A fresh hosted demo produced a Gemini summary and draft without sending a chat message. See [backlog evidence](REMAINING_WORK.md) for role, race, reminder, safety and model details.

The local sustained script ran 180 desk reads over 90 seconds at four concurrent clients. Median latency was 96 ms and p95 was 158 ms. It exercises the in-process ASGI app, temporary database, synthetic carrier and isolated scheduler. No production load was generated.

# Official brief verification

An earlier local release passed 52 backend tests, six frontend unit checks and seven Chromium journeys. The evaluator test for a lost write response uses a synthetic TMS that applies the slot and raises a 503. Read-back confirms it. A repeated affirmative message produces no second booking. The timeline test separates brand, shipment and tenant while retaining prior attempts. OpenRouter tests use a simulated SDK transport with a dummy credential. No live OpenRouter performance claim is made.

The latest offline replay matched 300 outcomes and 359 extracted fields with no model calls. The desk tests cover deduplication, which cases count toward the rescue proxy and valid denominators for INR costs. No hidden cases or official points were measured.

# Verification update · 25 December 2026

* Backend passed 47 tests, frontend passed five unit checks and seven Chromium journeys passed locally and on Vercel. New cases cover the Hindi handoff, PNG logo upload and expired-link cleanup.
* The live /api/eval flow used five fresh sandbox shipments under a disposable key. An independent TMS read confirmed the evening slot and date, corrected address, PREPAID_PENDING, RTO_CONFIRMED and opt-out. The address change left the shipment at NDR. No payment or delivery completion was inferred.
* Three concurrent Supabase sessions each received the correct role. Admin and agent saw 2,004 cases and ten brands. The scoped brand saw 202 cases, one brand, no message history and no link-creation permission. All three tokens returned 401 after app logout. Supabase local sign-out returned 204 for each. The two temporary accounts were removed.
* A SQLite backup restored into a separate database passed integrity and foreign key checks and a message decrypted correctly. No hosted restore was performed.
* A bounded local Windows drill ran 180 paginated reads across eight clients in 2.81 seconds. The median was 123.5 ms, p95 was 159 ms and the maximum was 203 ms. It used an in-process client and a disposable SQLite database. This does not measure sustained hosted capacity.
* See [model evaluation](LLM_EVALUATION.md) for the independent synthetic checks, transport failures and local routing audit.

The [deployed code workflow](https://github.com/koreupendar/dellivery-ndr-rescue/actions/runs/51725855479) passed on Linux, including the Docker build. The latest hosted browser pass completed six journeys immediately. One desk assertion timed out after 12 seconds waiting for an agent reply while the request was still pending. A separate retry of that entire journey passed in 8.4 seconds. The earlier seven-test hosted run passed together. Allow for intermittent latency on the free infrastructure.

## Earlier release record

# Verification report · 24 December 2026

Release 44c38e0 · [GitHub Actions record](https://github.com/koreupendar/dellivery-ndr-rescue/actions/runs/51630697614)

| Check | Observed result |
|---|---|
| Backend | 28 pytest cases passed on Windows and the hosted workflow succeeded on Linux. Tests use a temporary local database. |
| Frontend | Three Vitest tests passed. TypeScript, unused-variable checks and Vite build passed. |
| Browser | Six Chromium journeys passed locally and against the public Vercel deployment with isolated simulated data. Coverage includes desk controls, brand settings, mobile booking, address, pending payment, refusal, Hindi switching, support and STOP. |
| Reliability | Exercised missed acknowledgement reconciliation, reuse of the original key after a failed send, expired leases, throttling, timeout and 500 retries, duplicate hint and confirmation handling. |
| Security | Tested wrong-tenant access, a second shipment with a customer link, stale and expired tokens, role restrictions, sensitive text, injected instructions, zero-width STOP and disabled evaluator routes. Bandit at medium and higher, dependency audits and the history scanner passed their configured checks. |
| Database | Local Alembic reached v1. Supabase TLS verified with the public CA. Twelve public tables have RLS, including the migration table. Realtime publication contains the signal table. Security advisor returned no findings after removing browser execute permissions on a database event trigger. |
| Deployment | Railway Docker release, Vercel production URL and public proxy returned successfully. Direct and proxied health reported the database and worker available. The private judge session was checked against the API. |
| Pilot | 300/300 labeled outcomes, 359/359 extracted fields and 272/279 first-turn language labels with local logic. See [methodology](LLM_EVALUATION.md). |

## Live TMS verification

An isolated sandbox tenant was seeded with 2,000 NDRs. The feed returned a first page of 50 and a next-page cursor. A missing language preference initially interrupted ingestion. The fix handles null preferences and was redeployed. The final queue contained 2,004 distinct NDR IDs after additional synthetic test activity. Registration and one authenticated webhook hint job completed. The paginated cursor returned to page one.

| Operation | Independent evidence |
|---|---|
| Reattempt | Two POSTs using one key produced one REATTEMPT_SCHEDULED timeline entry and the expected date and slot. |
| Address | The returned address matched all four fields and the timeline contained ADDRESS_UPDATED. Shipment status remained NDR. |
| Prepaid | PAYMENT_LINK_SENT with PREPAID_PENDING. No settlement was inferred. |
| Return | RTO_CONFIRMED. |
| STOP | CUSTOMER_OPTED_OUT and the opt-out flag set. |
| Pincode | One serviceable code and one unserviceable code were correctly distinguished. |

The public evaluation route received a second isolated sandbox key, fetched a fresh shipment, returned one opening message, proposed a booking and accepted a separate confirmation. All three requests returned 200. An independent shipment read reported REATTEMPT_SCHEDULED. Remaining write types were verified at the adapter boundary and separately through simulated chat tests.

## Exceptions and gaps

One repeated public run with a 35-second per-test limit timed out loading the case drawer. Both health endpoints then returned 200. The complete rerun with a 75-second limit took 45.9 seconds across six journeys, with the address scenario completing in 6.9 seconds. No root cause or uptime guarantee is inferred.

No live external inference, sustained load benchmark, real customer contact or verified delivery outcomes were measured. The tests do not establish universal security, financial impact or official judging scores.

## Staff Realtime follow-up · 25 December 2026

Five Vitest checks passed including non-staff exclusion, reconnection catch-up, event coalescing and cleanup. Type checking and the Vite build passed. A private agent signed in via Supabase Auth and the live API accepted that session. A subscription without a client-side tenant filter received one pilot signal and zero signals for another test tenant. The deployed browser displayed Realtime connected before and after a reload. A synthetic notification triggered successful refreshes of the desk and open detail within 1.5 seconds in this run. Sign-out returned to the login page. This timing is a single observation, not a service guarantee.

The browser keeps staff sessions in sessionStorage. Only admin and agent sessions subscribe. Notifications contain no conversation text. API polling continues as a fallback. The judge code and demo sessions remain separate.
