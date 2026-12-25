# API reference

[Public health](https://rescue-api-production-70f74a50.up.railway.app/health) responds with database, worker and mode flags. Use JSON and HTTPS. The browser reaches the API through the Vercel proxy. Staff and customer requests require a bearer token. Do not place credentials in query strings or logs.

| Method and path | Contract |
|---|---|
|POST /api/demo|Empty object. Issues an isolated demonstration session on hosted builds.|
|POST /api/session|Private judge code in a code field. Issues one hour of sandbox agent access.|
|GET /api/desk|Authorized queue, role, brands, and administrator usage totals.|
|GET /api/cases/{id}|Scoped metadata, timeline and conversation. Brand managers have a restricted view.|
|POST /api/cases/{id}/link|Agent or admin issues a 15-minute customer session.|
|POST /api/cases/{id}/messages|Customer text, request_id, current version, optional choice, nonce, lang and address fields. Confirmation must carry the current nonce.|
|POST /api/cases/{id}/control|Agent or admin. Send version and action take, message or release. Messages require text.|
|PUT /api/brands/{id}|Admin only. Name, logo monogram, hex color, tone, greeting, languages, allowed actions and handoff threshold.|
|POST /api/webhook|Checks a per-deployment callback token. Only a syntactically valid AWB can schedule an authenticated carrier lookup.|

## Evaluation

[Conversation creation](https://rescue-api-production-70f74a50.up.railway.app/api/eval/conversations) accepts POST, not a browser visit. Use only a disposable sandbox key. The deployment uses ENABLE_EVAL_HOOKS=true. A nonempty EVAL_TOKEN additionally gates both endpoints on private installations.

```http
POST /api/eval/conversations
Content-Type: application/json

{"awb":"SANDBOX_AWB","tms_api_key":"SANDBOX_KEY"}
```

```json
{"conversation_id":"opaque_id","messages":[{"text":"Opening message"}]}
```

```http
POST /api/eval/conversations/{id}/messages
Content-Type: application/json

{"text":"Tomorrow morning"}
```

The reply object contains a messages array with text entries. Send an affirmative follow-up only after reviewing the proposed date and slot. The evaluator uses the same engine, current locked proposal and carrier executor. STOP returns an empty messages array. A pending verification can return 503. Check the carrier timeline before resubmitting. Invalid credentials, missing cases, stale versions, validation failures and throttling produce 401, 404, 409, 422 and 429 respectively.

Carrier endpoint definitions are from the [TMS root](https://d2fx6o52qv8n2b.cloudfront.net/). No payment settlement endpoint is documented. No payment URL is invented or exposed.

## Desk extensions

* GET /api/desk?offset=0&limit=100 accepts 1–500 rows and returns next_offset or null. The default unpaged response supports dashboard-wide totals. Pages use update time then case ID. Reload if records change mid-page.
* POST /api/logout marks the current signed session revoked. The frontend also signs out of Supabase.
* POST /api/jobs/{jid}/retry requeues a dead reminder, handoff or registration for its own admin. There is no manual dispatch retry.
* POST /api/demo/inference uses only a fixed synthetic English example for a disposable demo administrator. The body is ignored. At most two previews can run per rolling day across the deployment. A disabled model or exhausted limit returns available=false.
* Brand settings accept a 40 × 40 PNG data URL in image. The editor rasterizes a PNG or JPEG locally. Empty image restores the monogram.
