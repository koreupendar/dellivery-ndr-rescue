# Requirements traceability

Compared against the official Dellivery NDR Rescue brief supplied by the participant, pilot v1.1 and the sandbox contract. The permitted WhatsApp-style web chat is the customer channel. Listed weights describe the rubric. No official score or hidden-case performance is claimed.

| ID | Requirement | Implementation | Tests and verification | Status |
|---|---|---|---|---|
| M1 | Explain the client workflow, root causes, goals, limits and rollout within two pages | discovery.md | Read both pilot notes and audited 2,000 unique events plus 300 samples | VERIFIED |
| M2 | Ingest the sandbox feed, reconcile missed webhooks, throttle and retry | backend/app/tms.py, worker.py, engine.ingest | test_feed, test_safety, live feed and hint, 2,004 distinct events | VERIFIED |
| M3 | Multilingual free-text and guided customer recovery | backend/app/language.py, copybook.py, engine.py, frontend/src/Chat.tsx | Four-language replay, mobile Chromium and Hindi escalation | TESTED |
| M4 | Confirm only valid actions and write each change once | engine.confirm, engine.queue, worker.dispatch | Five public evaluator actions. A lost reschedule acknowledgement and duplicate confirmation produced one write. Staff history spans attempts for the same tenant, brand and AWB | VERIFIED |
| M5 | Desk queue, oversight, metrics and intervention | frontend/src/Desk.tsx, Overview.tsx, main.tsx, backend/app/main.py | Live queue, filters, takeover, replies, resolution times and action-based rescue percentage. Final delivery is unavailable | TESTED |
| M6 | Privacy, safe language, STOP, opt-out and access isolation | auth.py, ai.py, engine.py, migrations | Role, invalid token, policy and STOP tests, advisor checks. Live admin, brand and agent isolation and logout verified | TESTED |
| G1 | Reproducible replay with metrics and evaluation caveats | backend/scripts/replay.py, replay.json, LLM_EVALUATION.md | 300/300 offline. Analytics shows ₹0 ÷ 152 simulated rescue actions = ₹0.00 per estimated rescue under free allowances, plus the selected period and a separate calculator for confirmed deliveries | IMPLEMENTED (estimate) |
| G2 | Brand-aware settings and role restrictions | Options, brand route, Brands editor | Demo browser changed one brand. Uploaded logo and monogram supported | TESTED |
| E | Two POST routes, supplied-key isolation, verified synchronous outcome | main.evaluate and evaluate_message | Both exact POST hooks enabled with ENABLE_EVAL_HOOKS. Isolated key, response shapes, synchronous acknowledgement loss and read-back tested | TESTED |
| AI | Hybrid advisory inference and provider management | backend/app/ai.py | Invalid output, provider failure and budget tests. Gemini advisory routing and synthetic benchmarks | PARTIAL |
| B | Bonus features | Carrier serviceability plus Hindi and Tamil script replies | Sandbox postcode checks and multilingual replay. No outbound calls | TESTED |
| R | Genuine history, public repository, reproducible build | GitHub, README, Dockerfile and .github/workflows/verify.yml | Public repository created 24 December 2026. Compare with the portal unlock timestamp, which the supplied text omits | PARTIAL |
| D | Discovery, architecture, usage disclosure, runbook and walkthrough | README, ARCHITECTURE and docs directory | Cross-links checked | IMPLEMENTED |
| H | Public frontend, backend, worker and availability through judging | frontend/vercel.json, railway.json, Supabase | Public smoke tests passed. Trial lifetime remains a risk | PARTIAL |
| S | Participant review and submission | SUBMISSION.md | Private portal details unavailable. No submission performed | BLOCKED |

The address endpoint updates address fields while leaving the shipment at NDR. The payment endpoint reports PREPAID_PENDING. These observations determine the app's wording and counters. The TMS does not document a signing header, so callbacks carry a scoped token and only cause authenticated reads.

## Rubric review

| Category | Weight | Review evidence |
|---|---:|---|
| Discovery | 10 | [Workflow, baseline, risks and scope](discovery.md) |
| TMS integration | 15 | [Client](../backend/app/tms.py), leased dispatch and polling |
| Agent | 20 | [Offline evaluation](LLM_EVALUATION.md) and customer chat |
| Write-back | 15 | [Evaluator and lost acknowledgement tests](../backend/tests/test_workflows.py) |
| Operations | 15 | Desk, shipment history and analytics |
| Safety | 10 | [Access, privacy, retention and opt-out](SECURITY.md) |
| Engineering | 15 | [Deployment](DEPLOYMENT.md) and [test report](TEST_REPORT.md) |
| Bonus | Up to 30 | Check an invalid pincode and switch to Tamil or Hindi in the web chat |

Analytics groups shipments by brand and AWB within the selected period. Contacted means at least one reply, including STOP. The rescue proxy counts only shipments whose latest case was resolved through an address correction or a reattempt. Its denominator is all distinct shipments in the period. Resolution time measures elapsed time from the failed attempt to verified action, including returns. The cost calculator uses independently confirmed rescues rather than this proxy.

The [latest verification record](REMAINING_WORK.md) separates live, local and still unverified work.
