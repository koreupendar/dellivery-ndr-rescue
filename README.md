# Dellivery NDR Rescue

[Open the app](https://dellivery-ndr-rescue-zeta.vercel.app) · [API health](https://rescue-api-production-70f74a50.up.railway.app/health) · [Release tests](docs/TEST_REPORT.md) · [Architecture](ARCHITECTURE.md)

When a courier cannot complete a delivery, a delayed call can leave the customer without a way to correct it before the parcel is sent back. This pilot turns each failed attempt into a traceable web conversation. Staff can inspect a shipment, take over and see whether the carrier actually recorded the requested change.

## Try it

1. Select **Explore demo**. No login is needed. A hosted demo uses a separate temporary workspace with 48 simulated cases.
2. Open the first waiting shipment, then **Customer chat**. Pick **Reschedule** and an offered day and slot, or type a request in English, Hindi, Hinglish or Tamil. The assistant asks for confirmation.
3. Try a different case for a corrected address, a prepaid request or a return. Ask for support, go back to the desk and select **Take over**. STOP cancels follow-up.
4. Use **Analytics** for customer contact, resolved cases, an action-based rescue percentage, elapsed time and a ₹ cost calculator. **Brands** controls the demo's appearance, languages, workflow availability and escalation preferences.

In an open case, **Suggest reply** prepares a staff-only summary and draft. Take over to review and edit a reply before manually sending it. **Analytics** shows agent activity and carrier exceptions. See the [remaining work review](docs/REMAINING_WORK.md).

**Judge access** requires the private code supplied outside this repository. This role sees the real TMS sandbox feed. Confirming changes there modifies the sandbox. Staff email login requires a separately provisioned Supabase Auth account. Keep customer links and access codes private.

## Development

Use Python 3.13 and Node 22.12 or newer. Run these commands from a clean checkout on macOS or Linux. In PowerShell activate the virtual environment with `.venv\Scripts\Activate.ps1` and use `npm.cmd` if npm scripts are restricted.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/dev.in -c backend/requirements.txt
python -c "from pathlib import Path;import secrets;Path('.env').open('x').write('APP_MODE=demo\nAPP_SECRET='+secrets.token_urlsafe(32)+'\n')"
cd backend
python -m alembic upgrade head
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

The environment creation command refuses to overwrite an existing file. Keep the same APP_SECRET across restarts. In another terminal run from the repository root.

```sh
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173. Local demo mode uses a persistent SQLite database and shared fictional data. Hosted mode uses PostgreSQL, a FastAPI API and leased jobs. See [.env.example](.env.example) and [deployment](docs/DEPLOYMENT.md). Set only the public Supabase project URL and publishable key in the Vite build. No browser code needs a carrier key.

## Verification

Run from the repository root with the Python environment active. Playwright starts its own test servers on ports 8000 and 4173. Stop local development servers using these ports first.

```sh
cd backend
python -m pytest -q
# Optional, with the official input stored outside Git
python -m scripts.replay /path/to/sample_conversations.jsonl
cd ../frontend
npm ci
npm run lint
npm test
npm run build
npx playwright install chromium --only-shell
npm run e2e
```

Only against your own disposable TMS sandbox, set TMS_API_KEY privately and run `python -m scripts.smoke` in backend. This creates synthetic shipments and performs actual sandbox writes. No supplied pilot files are redistributed.

## Scope and limitations

* React, Vite, TypeScript and Tailwind power the web experience. FastAPI, SQLAlchemy, Alembic, PostgreSQL and HTTPX manage the carrier workflow.
* State, templates and local interpretation drive the deployed chat. Gemini 3.1 Flash-Lite with Gemini 3.5 Flash-Lite fallback can suggest an intent and sentiment for ambiguous delivery requests using a restricted vocabulary. Try **Explore demo → Analytics → Run example** for a fixed synthetic check. OpenAI, Groq and OpenRouter remain disabled. OpenRouter supports opt-in free models through the OpenAI-compatible SDK. See [AI disclosure](docs/AI_USAGE_LOG.md) and [evaluation](docs/LLM_EVALUATION.md).
* The chat models a customer channel in the browser. It does not send WhatsApp messages or calls. A payment-link request stays pending. Returned parcels are resolved separately from recoveries. No final delivery or savings are inferred.
* The client and server run on free or trial resources. Public availability for the full judging period is unconfirmed.

Read [pilot discovery](docs/discovery.md), the [requirement map](docs/REQUIREMENTS_TRACEABILITY.md), [API](docs/API_DOCUMENTATION.md), [data model](docs/DATABASE_DESIGN.md), [security boundaries](docs/SECURITY.md), [operations](docs/OPERATIONS_RUNBOOK.md), [walkthrough](docs/WALKTHROUGH.md) and [submission worksheet](docs/SUBMISSION.md).
