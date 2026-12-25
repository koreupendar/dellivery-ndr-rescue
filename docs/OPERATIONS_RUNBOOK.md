# Desk and service runbook

## Start of shift

Open the health URL and confirm the database and worker flags. Use **Judge access** only on the competition sandbox. **Explore demo** operates on disposable fixtures. Inspect open counts and recent events. A large initial queue is expected from the historical seed. Do not treat historical contacts as on-time messages.

Select an AWB to review the issue, language and action timeline. **Take over** pauses automation. Wait for an acknowledged agent reply before returning the conversation to the assistant. **Customer chat** opens a short-lived view. The link button copies a private link that must be shared only with the intended customer. There is no outbound WhatsApp or SMS integration.

## If something fails

| Symptom | Check and response |
|---|---|
| Queue stops growing | Check health, poll due time, error code, attempts and page cursor. A 429 pauses the shared quota. A repeated authentication error requires an updated carrier key. Never clear the database to restart polling. |
| Ambiguous booking | Compare the original date, slot, key and timeline with current carrier evidence. Retry only through the existing job. Do not create a fresh booking to test a previous one. |
| Webhook delivery gap | Inspect registration and hint jobs. The next paginated sweep reconciles missed events. Unknown webhook data alone never creates an authorized shipment. |
| Agent and customer disagree | Pause automation, inspect the last confirmation and verify the courier timeline. Explain uncertainty and escalate instead of promising a reversal. |
| Payment pending | Verify the payment-mode state. Refer settlement questions to authorized support. Never request a PIN, OTP or card. |
| STOP | Confirm local suppression first and review the opt-out job. A failed carrier call does not reopen messaging. |
| Provider outage | Leave deterministic actions active. Check aggregate usage, malformed outputs and recent failures. Disable the provider if necessary. |
| Database outage | Suspend new writes. Recover service and wait for expired leases to be reclaimed. Check action IDs before replaying. |
| Expired session | Sign in again. A customer needs a new link from an authorized agent. Never post a capability in a public issue. |

Inspect only non-sensitive counters using an authorized database account.

```sql
SELECT kind, state, error, count(*) FROM jobs GROUP BY kind, state, error;
SELECT status, kind, count(*) FROM actions GROUP BY status, kind;
SELECT count(*), count(DISTINCT event) FROM cases WHERE tenant = 'pilot';
```

Check trial balance regularly. If capacity is insufficient, arrange approved hosting before exhaustion. No automatic payment, artificial traffic or automatic competition submission is configured.

## Recovery drills and rollback

Use Analytics to inspect failed background jobs. Confirm the cause is resolved before retrying a reminder, handoff or callback registration. Repeated failures need a carrier or service check. A dispatch with uncertain evidence remains a manual investigation.

For an AI incident set LLM_DAILY_CALLS to zero, redeploy and check the worker and customer flow. For a release incident, select the previous verified Railway commit and matching Vercel deployment. Check schema compatibility first. These desk and inference changes do not add tables. Keep the same application encryption secret during rollback. Verify health, signed access and an isolated demonstration before resuming.

Run python -m scripts.loadcheck from backend for the local eight-client desk read drill. Run pytest tests/test_release.py for the isolated SQLite backup and restore exercise. A hosted restore still needs a separate approved PostgreSQL target. Restore to an isolated database with polling, callbacks and dispatch disabled, then check foreign keys, row counts, decryptability and tenant isolation. Never point the production worker at a restored copy during a drill.
