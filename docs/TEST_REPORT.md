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

## Staff Realtime follow-up ? 25 December 2026

Five Vitest checks passed including non-staff exclusion, reconnection catch-up, event coalescing and cleanup. Type checking and the Vite build passed. A private agent signed in via Supabase Auth and the live API accepted that session. A subscription without a client-side tenant filter received one pilot signal and zero signals for another test tenant. The deployed browser displayed Realtime connected before and after a reload. A synthetic notification triggered successful refreshes of the desk and open detail within 1.5 seconds in this run. Sign-out returned to the login page. This timing is a single observation, not a service guarantee.

The browser keeps staff sessions in sessionStorage. Only admin and agent sessions subscribe. Notifications contain no conversation text. API polling continues as a fallback. The judge code and demo sessions remain separate.
