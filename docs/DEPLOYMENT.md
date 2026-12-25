# Deployment

The live frontend is [Vercel](https://dellivery-ndr-rescue-zeta.vercel.app). The [Railway API](https://rescue-api-production-70f74a50.up.railway.app/health) runs the root Dockerfile with a worker thread. Both point at a dedicated Supabase project. Only the backend connects to PostgreSQL and the sandbox. The Vercel and Railway releases are independent.

1. Create a fresh Supabase project. Use the Supabase migration snapshot on an empty schema, or run Alembic under a provisioning role. Keep RLS enabled and restrict the browser to the signal table. Provision a dedicated runtime login with DML and sequence rights for the application tables and RLS policies permitting it to process them. Do not give this login schema ownership or role management.
2. Use the Supabase session pooler on port 5432. Set DATABASE_URL with the postgresql+psycopg scheme, sslmode=verify-full and sslrootcert=/srv/backend/supabase-ca.crt. Verify the CA against [Supabase's SSL guide](https://supabase.com/docs/guides/platform/ssl-enforcement). The image uses the public CA bundled under backend. Never downgrade certificate checks.
3. Configure APP_MODE=sandbox, APP_SECRET, TMS_API_KEY, SUPABASE_URL, FRONTEND_ORIGIN, JUDGE_CODE, PUBLIC_API_URL, WEBHOOK_SECRET and ENABLE_EVAL_HOOKS. Use independent random secrets. Set PORT=8080. Configure only approved inference providers. WORKER=true starts the worker alongside the API. To separate it, use WORKER=false for the API and run python -m app.worker in the same backend image.
4. Run the verification workflow and promote an inspected commit to Railway. The service is pinned to an explicit Git commit. Later pushes alone do not update the running container. Set the health path to /health. Check both flags and confirm the queue grows. Disable evaluator routes when no longer needed.
5. In frontend/vercel.json set both proxy destinations to the Railway origin. Set the public build variables VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY. Leave VITE_API_URL unset for same-origin proxying. From frontend run npm ci, npm run build and vercel deploy --prod. Confirm the stable domain matches FRONTEND_ORIGIN.
6. Authorize staff through Supabase Auth with a provisioned email account and app_metadata containing tenant pilot and role admin, agent or brand. Brand roles require the internal brand ID. Use asymmetric JWT signing. Judge access is a separate sandbox-only session. Do not create public privileged credentials.
7. Check the production domain in a fresh browser, run the demo E2E tests and check TMS write evidence with a disposable evaluation key. Confirm private access, lease recovery and advisor findings after each deployment.

Rollback uses the previously successful Railway commit and Vercel deployment. Check database compatibility before switching. No workflow automatically publishes a failing branch. No scheduled traffic is used to keep a service awake. Monitor trial usage and the database through the judging period.

## Gemini

The private service variables are GEMINI_API_KEY, GEMINI_MODEL, LLM_APPROVED, LLM_DAILY_CALLS, LLM_DAILY_USD and LLM_PROFILES. This sandbox uses gemini-3.1-flash-lite, gemini as the only approved provider, 20 calls and a USD 0 allocation. Use a measured per-language profile matching the configured model. Review [evaluation](LLM_EVALUATION.md) before changes. Do not expose credentials with a VITE prefix. To disable inference, set the call cap to zero and redeploy.

## Optional OpenRouter integration

Set OPENROUTER_API_KEY in the ignored root .env file. The template uses google/gemma-4-31b-it:free and https://openrouter.ai/api/v1. The adapter accepts only this API host, models ending in :free and a zero-cost profile. It requests providers that deny data collection. If no compatible route is available, local clarification remains active.

For an authorized synthetic evaluation, run python -m scripts.benchmark --provider openrouter --free-plan-confirmed from backend. Check the [model](https://openrouter.ai/google/gemma-4-31b-it:free) and [provider routing options](https://openrouter.ai/docs/features/provider-routing) first. To opt in, merge the measured model-specific profile into LLM_PROFILES and add openrouter to LLM_APPROVED. Never use a different model’s scores. A local key alone does not change live traffic.

The active Gemini fallback uses GEMINI_BACKUP_MODEL and a matching gemini_backup entry in LLM_PROFILES. It uses the existing approved Gemini credential, provider-level minute limit and application-wide daily limit. Disable it by clearing the backup model. Only Gemini is enabled. Staff alerts appear in Analytics, backed by the worker heartbeat and exception list. Structured Railway logs remain the second channel. Sentry and outbound notifications are off.
