# Storage and isolation

```mermaid
erDiagram
 TENANTS ||--o{ BRANDS : owns
 TENANTS ||--o{ CASES : scopes
 BRANDS ||--o{ CASES : configures
 CASES ||--o{ MESSAGES : contains
 CASES ||--o{ ACTIONS : confirms
 CASES ||--o| TICKETS : escalates
 CASES ||--o{ AUDIT : records
 CASES ||--o{ USAGE_RECORDS : meters
 CASES ||..o{ JOBS : schedules
 ACTIONS ||..|| JOBS : dispatches
 TENANTS ||..o{ RESCUE_SIGNALS : refreshes
```

Case combines a shipment snapshot, one NDR and one conversation. The unique key is tenant plus NDR ID. It stores AWB, city, amount, recorded failure and attempt, UTC epoch timestamps, state, response flags, version, preferred language and an encrypted pending proposal. The carrier retains customer identity, telephone, original address and item details. Supabase Auth manages staff identities. The subject on a ticket is the authenticated actor. Demo and judge sessions are short-lived signed capabilities.

Messages have a case-scoped unique request ID and encrypted bodies. Confirmed actions have a unique nonce, encrypted payload and evidence status. The job target is a polymorphic ID, with uniqueness by job type and target. Row locks and version checks serialize edits. PostgreSQL workers claim jobs with SKIP LOCKED, an attempt counter and a 120-second lease. SQLite is for local use only. Runtime state holds the cursor, worker heartbeat, quota buckets and budget lock.

The deployed schema uses the SQL snapshot in backend/migrations/supabase.sql and a separate restricted login. All twelve public tables including the migration ledger have RLS. Only the signal table enters the realtime publication. Tenant and brand policy checks also happen in FastAPI. The backend role is trusted for cross-tenant processing. A compromised server role would be able to read all application rows.

New environments can use Alembic v1 on an empty database instead of the snapshot. Do not execute both. The initial Alembic migration imports the original mapped metadata. Freeze it into explicit DDL before modifying those models. Future changes require separate revisions. Back up before rollout. Destructive downgrades are disabled.
