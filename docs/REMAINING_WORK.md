# Delivery review · 26 December 2026

## Latest update

[Follow-up results](TEST_REPORT.md) supersede the previous carrier provisioning blocker for the five agent actions. All five passed with a disposable live carrier and a local agent API. Full hosted browser-to-carrier testing remains separate. Recovery checks now include a fresh local cluster with the source offline.

## Free-tier follow-up

* **A05, A12, H02, H11, H12** — Both free Gemma variants on OpenRouter returned 429 on their first request. A further check after cooldown had the same result. The key remains local. Gemini 3.1 and 3.5 share one provider.
* **A07, D01–07, D09, D10** — All four new Gemini probes extracted the intended day and slot. Clarification covers negated, conflicting and past dates. The calendar test now verifies Sunday exclusion separately. Customer controls, errors, expired links, tracking information and private detail placeholders have localized copy. Automated accessibility checks cover eight views. A human screen-reader review remains open.
* **C06–09, G04–06, G09** — The Supabase check copied all 12 public tables temporarily, verified contents and key relationships, and discarded the copies. An independent local restore checked 302 synthetic records in 11 application tables. Two processes enforced shared limits. A real local database stop and restart verified 503 handling and recovery. The isolated rotation round trip checked 198 encrypted fields. No production outage, secret replacement or independent backup of hosted Auth was attempted. See the [runbook](OPERATIONS_RUNBOOK.md).
* **C08, F08** — Supabase session membership is verified per request and in the staff signal policy. Two live admin sessions each loaded five pages. Sign-out across devices rejected both tokens with HTTP 401 and cleared the second desk. Page revisions protect metrics from mixed refreshes. The client still assembles the full scoped queue in memory for reporting.
* **D08, E01, E09** — The earlier public evaluator tests remain valid evidence for the five test-carrier outcomes. Current provisioning attempts returned HTTP 500 before a disposable account could be created, so the new live browser exercise is blocked. The pilot account was left unchanged. All five browser flows passed against an offline carrier that accepted writes and returned errors instead of acknowledging them. A simulated 429 with real PostgreSQL quota state recovered after its delay. The hosted quota was never intentionally exhausted.
* **E08, I01–02, I05–10** — A 600-second run completed 1,200 desk reads, 300 callbacks and 300 polls with two unique events. Analytics now records worker gaps. The local demo is the fallback for walkthroughs. No full hosted rollback or guaranteed uptime through judging. Railway reported USD 0.09 covered usage and USD 0 due at inspection.
* **H08–10** — The [review worksheet](BLIND_REVIEW.md) and offline scorer support independently supplied examples. External review, confirmed delivery outcomes and actual rescue costs require outside evidence. Outbound calls remain optional and disabled.

## Earlier evidence · 25 December 2026

This review maps the 96 supplied backlog IDs to actual evidence. A test result applies only to the described environment and examples. No competition score is inferred. See [model results](LLM_EVALUATION.md), [test evidence](TEST_REPORT.md), [official requirements](REQUIREMENTS_TRACEABILITY.md) and the [runbook](OPERATIONS_RUNBOOK.md).

## Model integration and evaluation

| IDs | Result |
|---|---|
| A01, A04, A06, A10, A13, A15 | Gemini live. Two Flash-Lite models completed 24 new synthetic examples each. Aggregate usage records include latency, tokens, failures and cost reservations. Sentiment is advisory. |
| A02, A03 | Groq and direct OpenAI access are disabled by owner choice. |
| A05, A12 | Quality, profile, price, health and budget routing implemented. A real Gemini 3.5 call succeeded after a simulated 3.1 timeout. This does not cover a Google-wide outage. OpenRouter returned upstream HTTP 429 repeatedly. No key was uploaded to Railway. |
| A07, A08, A09, A11, F01 | Staff can request a summary, sentiment, day, slot and localized reply draft. Context includes up to three filtered turns and selected state. The model returned four correct slots and three days in four functional probes. Human review is required. The automated customer flow retains localized copy and explicit confirmation. |
| A14 | [Provider review](SECURITY.md) covers free-tier data handling and retention limits. |
| H01 | Excluded by owner instruction. The entire pilot corpus is evaluated offline. There were zero model calls in the 300-case replay. |
| H02, H11, H12 | Gemini 3.1 primary, Gemini 3.5 fallback. No eligible second provider completed a live benchmark. No paid route was enabled. |
| H03, H04, H05, H06, H07, H09 | The 24 synthetic inputs were distinct from the earlier 40 and frozen before comparing both models. Both returned 24 valid and matching predictions. Language is supplied as a hint. This is an internal holdout, not a third-party blind evaluation. |
| H08 | The configured budget is zero USD. Usage is measured, invoices are unavailable and no actual delivery cost is claimed. |
| H10 | Regression coverage includes ambiguity, contradiction, clarification, two-stage sequencing, changed proposals, stale nonces and separate confirmation. Independent human assessment is still open. |

## Competition and data

| IDs | Result |
|---|---|
| B01, B02, B03, B04, B05, B09 | Reviewed the participant-supplied wording, scoring, six mandatory items, both optional items, bonuses and exact evaluator hooks. |
| B06, B07 | Public repository created 24 December within the [21–27 December Round 2 window](https://acciojob.com/aiopen). The public schedule lists final results on 11 January. The specific brief unlock timestamp, exact cutoff and full judging window are unverified. |
| B08 | The authenticated submission form and character limits are not in the supplied statement. No submission made. |
| C01, C02, C03, C04, C05, F12 | One persistent admin, one agent and two brand accounts verified with concurrent sessions. Brand scopes returned 202 and 200 cases individually, admin and agent 2,004 each. Browser checks verified ten editable brands for admin and no admin analytics for either brand. Real brand settings were left unchanged. |
| C06, C09 | Local SQLite backup, restore, decryption, integrity and database-error handling tested. Temporary PostgreSQL projection restored with no differences. Full independent hosted disaster recovery remains unverified. |
| C07, G09 | Expired workspace deletion, old signals, closed message and payload retention tested. No overdue tenant was observed at inspection. Long-term retention and deletion approval remain owner responsibilities. |
| C08, G05 | Browser logout plus API revocation verified with all four identities. Account-wide forced revocation and ongoing access reviews remain operational work. |

## Customer channel and transport

| IDs | Result |
|---|---|
| D01, D02, D03, D05, D06 | Added informal variants, explicit free-text language switching, date and slot memory and contradictory day checks. Additional unscripted conversations may still need clarification. |
| D04 | Compatible address plus valid slot requests collect the address first and require a second confirmation after carrier verification. Other conflicts prompt a choice. |
| D07, D09, D10 | Localized transcript roles, processing and closure text, increased mobile control sizes, added keyboard focus and reduced motion support. Expired links clear the session. Some errors and control labels remain English. No formal accessibility audit. |
| D08, E09 | Five live evaluation operations verified through the public API with synthetic shipments. Hosted UI journeys use simulated shipments. No real customer contacts. |
| E01 | Local 429 retry tests verify the supplied delay and a stable idempotency key. A live 429 occurred on OpenRouter. No forced carrier quota exhaustion on the deployment. |
| E02, E05, E06 | Worker heartbeat and poller observed after deployment. All 2,004 pilot cases had one reminder and one escalation, at least 1,800 seconds apart. Recovery of an expired lease was tested locally. |
| E03, E04 | Hosted disposable workspace races returned one 200 and one 409 for competing confirmations and for a takeover racing confirmation. Each produced one simulated write. |
| E07, F09 | Staff see uncertain and failed writes, errors, attempts and due times. Admin retry is restricted to eligible background work. Ambiguous carrier writes require evidence before any manual intervention. |
| E08, I06 | The 90-second local exercise included 180 reads, 45 duplicate callbacks and 45 polls. Exactly two distinct cases persisted, including the event missed by the webhook. This is not a production capacity guarantee. |

## Desk, security and hosting

| IDs | Result |
|---|---|
| F02, F03, F04, F05 | Multi-factor priority explanations, sentiment cues, seven-day claim/reply/handback counts, escalation reasons and workload are available. Counts do not measure individual delivery attribution. |
| F06, F07, F08 | Tenant-scoped admin usage and cost reservations, daily resolutions and trends, and optional API pagination. Full scoped reads remain in the browser for accurate aggregates at pilot scale. |
| F10, F11 | Brand tone, greeting, color, allowed actions, languages, handoff threshold and raster logo editor tested. |
| G01, G02, G03, G07, G08, G10 | Cross-tenant and brand checks, sensitive data exclusion, fixed vocabulary, synthetic injection filtering, webhook verification, generic error responses, tests and repository scans. Supabase flagged paid leaked-password screening as disabled. No penetration-test guarantee. |
| G04 | Hosted requests use PostgreSQL sliding windows keyed by IP digests. Database buckets were observed after deployment. Verify trusted proxy handling before adding replicas. |
| G06 | Field rotation dry run and commit tested on synthetic local data. No live secrets were replaced. A maintenance window and verified backup are required before live migration. |
| I01, I02, I05 | Free trial usage was USD 0.05 and bill USD 0.00 at inspection. Point-in-time worker health verified. Continuous availability through 31 January cannot be guaranteed. |
| I03, I04 | Dashboard worker warning and carrier exceptions plus Railway logs selected by the owner. Sentry and outbound alerts remain disabled. |
| I07, I08, I09 | A local b9823c7 → 9383f32 → b9823c7 → 9383f32 drill preserved 48 synthetic cases, database health and decryption at every restart. Database and lost-response failures are exercised locally. No deliberate hosted outage or production rollback. |
| I10 | Production health, role views and seven hosted browser tests passed. Accessibility work is incremental. |
