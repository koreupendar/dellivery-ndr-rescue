# Release status

**Working sandbox pilot. Competition submission remains conditional.**

**Verified** — Public repository and deployment, database and worker, paginated ingestion, callback registration and ingestion, carrier actions, evaluation booking, synthetic browser journeys, local regression and CI.

**Implemented with limits** — Guest demo and judge authentication are working. Staff sign-in and Supabase Realtime were verified on the deployed site with a pilot agent on 25 December 2026. Customer and guest updates use periodic API refresh. Agent replies and takeover work. Agents return control for customer-approved delivery changes. Branding supports a raster logo, monogram and greeting. Analytics are calculated from case state, with simple rule-based summaries and sentiment cues.

**Scope and limits** — Gemini 3.1 Flash-Lite is enabled for limited advisory classification. Gemini 3.5 is the backup. Staff can generate summaries and draft replies. Automated confirmations use localized templates. Sentry has no DSN. The official brief has been reviewed. The unlock timestamp and submission deadline are absent from the supplied text. No real messaging, voice, financial settlement verification, delivery attribution or alternate recipient is included. Free hosting does not guarantee continuous background processing through judging.

Review the [evidence](TEST_REPORT.md), [owner actions](HUMAN_ACTIONS.md) and [submission worksheet](SUBMISSION.md).

See the [detailed review of all 96 backlog IDs](REMAINING_WORK.md).
