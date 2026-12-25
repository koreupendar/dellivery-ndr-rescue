# Dellivery NDR Rescue

The pilot is a modular FastAPI service with a PostgreSQL work queue. One Railway instance runs the API and a worker thread to conserve trial credits. The same worker can run independently. Vercel serves a Vite application. PostgreSQL holds operational state, so browser refreshes and application restarts do not discard a pending proposal.

```mermaid
flowchart LR
  T[TMS sandbox] -->|webhook hint| W[Verify token]
  W -->|queue AWB| J[Leased jobs]
  J -->|paginated reads and rechecks| T
  T -->|authenticated events| I[Deduplicate by tenant and event]
  I --> DB[(Supabase Postgres)]
  A[Staff or judge] --> V[Vercel React]
  C[Customer link] --> V
  V -->|same-origin API proxy| B[FastAPI authorization]
  E[Evaluator] -->|isolated credential| B
  B --> R[STOP and local safety rules]
  R --> F[Conversation engine]
  R -.->|optional allowed words only| L[Provider router]
  L -.->|validated classification| F
  F -->|messages, draft, version, audit| DB
  F -->|confirmed action and job| J
  J -->|same idempotency key| T
  T -->|read-back evidence| DB
  DB -->|opaque staff signal| V
  V -->|authorized refresh| B
  B --> DB
```

## Boundaries

* The browser cannot select a tenant or submit an arbitrary carrier payload. The API verifies the staff token, judge session or customer capability. A customer capability is signed for one case for 15 minutes. The URL fragment is removed on first load.
* A webhook is a hint. The worker fetches the referenced AWB from the configured carrier. The cursor advances in the same transaction as case creation. A full sweep repeats because the feed can shift during paging. Polls leave ten of the thirty rolling requests per minute for interactive traffic. Every live process uses the same database quota row per key.
* One NDR owns a conversation. The engine reads structured memory rather than prompting with history. Local parsing handles dates in IST, slots, address evidence, opt-out, abuse and explicit confirmation. An unclear request can use Gemini 3.1 Flash-Lite after vocabulary filtering and quota checks. Confirmation text comes from the localized copybook.
* The customer accepts the stored proposal, with a nonce, 15-minute expiry and version. Changing the proposal generates a new nonce. Evaluator calls bind affirmative text to the current locked proposal. STOP bypasses stale-version rejection, silences the case and queues opt-out.
* A durable action and its job commit before the first carrier write. The action ID is the idempotency header. The worker checks current shipment state before retrying and reads it again after a write. An unresolved result stays uncertain or goes to the desk. A reminder job is separate from a handoff job. Each is unique per case.
* The staff takeover lock prevents automation while the ticket is active. Agents can answer or return control. Delivery changes must go through the customer confirmation flow. The payment action records a pending request, never an inferred successful payment.
* Demo workspaces use a different tenant and a simulated carrier. Evaluators have a separate tenant with an encrypted caller-supplied key. Neither can select the operator's TMS key.

## Trade-offs

The API supports offset and limit for paged reads. The pilot dashboard fetches the complete scoped queue for accurate browser aggregates. The client filters, sorts and paginates locally. Move these operations and aggregations server-side before expanding beyond pilot scale. Staff subscriptions observe only a tenant-scoped revision signal. Case detail and guest views refresh periodically. This avoids publishing sensitive transcripts. One worker is simpler and sufficient for the sandbox rate limit, but the initial import takes minutes. No outbound messaging network, proof of delivery, geocoding or alternate recipient is included.

See [schema](docs/DATABASE_DESIGN.md), [security](docs/SECURITY.md) and [operations](docs/OPERATIONS_RUNBOOK.md).
