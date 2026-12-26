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

## Offline rotation and backup

1. For a live maintenance window, suspend the API, pollers, dispatch workers and pending clients. Securely capture a logical PostgreSQL backup from a provisioning role and retain an encrypted, access-controlled copy of the corresponding old APP_SECRET separately. The scoped runtime user cannot back up the full Auth service. Follow [Supabase backup guidance](https://supabase.com/docs/guides/platform/backups) for Auth, database roles and platform-managed objects. Keep backups out of the source workspace.
2. Restore to an isolated destination with no outbound integrations. Validate row counts, tenant and brand references, job states and sample decryptability. Check Supabase Auth, RLS and Realtime policies separately. Keep the live database untouched until these checks pass.
3. In the isolated backend environment supply the current APP_SECRET and a distinct random NEXT_APP_SECRET via the secret store. Run python -m scripts.rotate with writers paused. It checks decryption and re-encryption of all stored message bodies, pending changes, carrier credentials and action payloads in a transaction that rolls back by default.
4. Only after a verified backup and an approved maintenance window, set MAINTENANCE_CONFIRMED=yes and run python -m scripts.rotate --commit-offline. Configure APP_SECRET to the new value on all backend instances before enabling any writes. Remove the temporary secret and maintenance flag. Existing locally signed sessions expire on the secret change. Reopen the desk, verify message readability and reconcile outstanding actions before resuming dispatch.
5. On failure before commit, the original key still applies. After commit, reverse the process with the keys exchanged while writers remain stopped, or restore the matched backup and key together. Never replay carrier writes from a backup without checking current carrier evidence.

The rotation script was tested against synthetic rows with rollback and commit. No production secret was rotated. A temporary PostgreSQL exercise copied only six fields from each of 2,004 pilot cases, verified the restored field set and brand references and dropped the temporary tables at commit. It was not an independent full-service backup.

## Free recovery checks

Run the following from backend in a development checkout. Use a locally installed PostgreSQL 17 binary directory with initdb, pg_ctl and postgres. The first exercise creates a temporary password-protected loopback cluster containing synthetic fixtures, uses two Python processes, deliberately stops only this cluster, verifies recovery and restores an encrypted archive into a fresh, independent cluster after stopping the source. It tests the application tables and secret migration. Hosted Auth, service configuration, policies and actual disaster recovery remain separate checks.

```text
python -m scripts.postgres_drill --pg-bin PATH_TO_POSTGRES_BIN
python -m scripts.endurance --cycles 300
```

For a hosted outage, preserve queued writes and the original encryption key. A local demo can continue for walkthroughs using the README startup steps with synthetic fixtures. Do not redirect live customer traffic or send any live carrier jobs from a restored copy. Once the original service is reachable, confirm the database and worker flags and check Analytics for gaps and uncertain actions before resuming. The app records recovered gaps of at least 150 seconds and displays the most recent 500 ending within seven days. This cannot detect an ongoing outage when the entire app is down.

The carrier browser exercise requires a built frontend and Chromium. With explicit permission to provision a new test account and five test events, run python -m scripts.browser_carrier --create-five-test-events from backend. It only uses a newly provisioned carrier key. The browser connects to the local app, which verifies each write with a separate carrier read. It never uses the pilot key or real customer contact information.

## Closing a claimed NDR

After **Take over**, send or clear any draft. Select **Mark as resolved**, choose the requested change and complete its fields. For a cancellation choose **Cancel / return order** and the reason. Select **Review resolution** to verify the shipment and details. Edit any mistake before submitting.

Use **Ask customer to confirm** unless the customer already explicitly approved the exact action and details in this chat. If approval is already recorded in the conversation, check the approval box and select **Confirm and submit**. The agent is responsible for verifying consent. Check the timeline for carrier verification. Online payment conversion remains pending until payment is independently verified.

Use **Close without shipment changes** only for support issues requiring no carrier action. This counts as resolved and is excluded from rescued shipments.
