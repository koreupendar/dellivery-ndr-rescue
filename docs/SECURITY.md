# Security boundaries and residual risks

Secrets live in the deployment environment or ignored local files. Browser builds take only the Supabase public project URL and publishable key. A TMS credential for an evaluation cannot be substituted by a default key. Credential fields, message bodies, pending addresses and action payloads are Fernet-encrypted. The server still needs access to decrypt and display an authorized conversation. City and AWB remain visible to relevant desk staff.

Supabase staff JWT verification uses the project's JWKS, audience authenticated, issuer and expiry. Use server-controlled app_metadata for tenant, role and optional brand. Do not assign authority from user_metadata. Local judge and customer tokens are signed separately from database encryption. The single judge code grants a sandbox agent session. Never publish that code. Revoking it stops new sessions. Existing sessions expire, and sign-out removes the browser session. Per-token immediate revocation is not implemented.

Webhook input has no authority to change an order. The service validates a callback token and fetches its own evidence. Keep the callback URL out of access logs. Request validation suppresses raw input. The server rejects oversized bodies, limits traffic in process, returns generic failures, disables framework access logs and records request IDs. The edge must strip untrusted forwarding headers. Multi-replica rate limits for public HTTP traffic and durable per-user revocation would be required before production.

The optional model receives only words in a small vocabulary and generic state. No raw address, payment secret or chat transcript is sent. Outputs cannot issue actions. The deterministic policy blocks common incentive promises and sensitive payment patterns. Text filters cannot guarantee semantic safety across all languages. Agent replies and brand copy need supervision.

The janitor expires guest tenants around two hours and evaluator tenants around 24 hours, periodically removes old refresh signals and clears message bodies and finalized payloads for closed cases beyond the retention period. Open cases, structured outcomes, audit events and opt-out suppression are retained. Verify the client's approved deletion and backup schedules before onboarding real customers.

Rotate TMS credentials and the judge code through Railway. Rotate the webhook token by changing WEBHOOK_SECRET and re-registering the callback. A new application master secret invalidates local tokens and cannot decrypt old data. Back up and re-encrypt rows with a controlled migration before replacing it. Never paste a key into a ticket, issue, log or screenshot.

For incident response disable affected entry points, preserve sanitized audit IDs and action keys, suspend further writes on ambiguous cases and compare the carrier timeline before resuming. The published pilot is for synthetic sandbox data only.
