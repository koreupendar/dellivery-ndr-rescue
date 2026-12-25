# Requirements traceability

Working baseline from the owner’s master prompt, pilot v1.1, kickoff and the live TMS contract. The [competition page](https://acciojob.com/aiopen) gives general rules. Private track wording, scoring, character limits, repository window and exact evaluator conditions are pending a direct comparison. IDs below are the working map.

| ID | Requirement | Implementation | Tests and verification | Status |
|---|---|---|---|---|
| M1 | Explain the client workflow, root causes, goals, limits and rollout within two pages | discovery.md | Read both pilot notes and audited 2,000 unique events plus 300 samples | VERIFIED |
| M2 | Ingest the sandbox feed, reconcile missed webhooks, throttle and retry | backend/app/tms.py, worker.py, engine.ingest | test_feed, test_safety, live feed and hint, 2,004 distinct events | VERIFIED |
| M3 | Multilingual free-text and guided customer recovery | backend/app/language.py, copybook.py, engine.py, frontend/src/Chat.tsx | Four-language replay, mobile Chromium and Hindi escalation | TESTED |
| M4 | Confirm only valid actions and write each change once | engine.confirm, engine.queue, worker.dispatch | Five sandbox write types and five public evaluator operations, duplicate key and lost response tests | VERIFIED |
| M5 | Desk queue, oversight, metrics and intervention | frontend/src/Desk.tsx, Overview.tsx, main.tsx, backend/app/main.py | Hosted demo E2E and real judge queue. Staff Realtime, reload and cross-tenant filtering verified | VERIFIED |
| M6 | Privacy, safe language, STOP, opt-out and access isolation | auth.py, ai.py, engine.py, migrations | Role, invalid token, policy and STOP tests, advisor checks. Live admin, brand and agent isolation and logout verified | TESTED |
| G1 | Reproducible replay with metrics and evaluation caveats | backend/scripts/replay.py, replay.json, LLM_EVALUATION.md | All 300 offline cases and separate synthetic Gemini comparison | PARTIAL |
| G2 | Brand-aware settings and role restrictions | Options, brand route, Brands editor | Demo browser changed one brand. Uploaded logo and monogram supported | TESTED |
| E | Two POST routes, supplied-key isolation, verified synchronous outcome | main.evaluate and evaluate_message | Mock key isolation and live synthetic booking. Private rubric comparison outstanding | TESTED |
| AI | Hybrid advisory inference and provider management | backend/app/ai.py | Invalid output, provider failure and budget tests. Gemini advisory routing and synthetic benchmarks | PARTIAL |
| B | Optional voice | Excluded pending mandatory checks, consent and budget | No calls placed | NOT_IMPLEMENTED |
| R | Genuine history, public repository, reproducible build | GitHub, README, Dockerfile and .github/workflows/verify.yml | Public repository created 24 December 2026. Hosted run passed | VERIFIED |
| D | Discovery, architecture, usage disclosure, runbook and walkthrough | README, ARCHITECTURE and docs directory | Cross-links checked | IMPLEMENTED |
| H | Public frontend, backend, worker and availability through judging | frontend/vercel.json, railway.json, Supabase | Public smoke tests passed. Trial lifetime remains a risk | PARTIAL |
| S | Participant review and submission | SUBMISSION.md | No submission performed | BLOCKED |

The address endpoint updates address fields while leaving the shipment at NDR. The payment endpoint reports PREPAID_PENDING. These observations determine the app's wording and counters. The TMS does not document a signing header, so callbacks carry a scoped token and only cause authenticated reads.
