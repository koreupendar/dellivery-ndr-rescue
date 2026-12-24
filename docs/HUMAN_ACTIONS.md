# Owner actions

Do not send passwords, API keys or one-time codes in chat. Use private service settings. No purchase is authorized.

| ID | Priority | Service and action | State | Dependency and verification |
|---|---|---|---|---|
| A1 | Critical | Compare participant-only FDE Build requirements and deadline | Pending | Open [India AI Open](https://acciojob.com/aiopen) and share the challenge text or PDF. Check against REQUIREMENTS_TRACEABILITY.md. |
| A2 | Critical | Public repository and free deployment | Verified | Owner approved release and scoped Railway variables. GitHub, Vercel, Supabase and Railway checks passed. |
| A3 | High | Approve a provider for live AI assessment | Blocked | No API key or measured profile. Use a private .env or Railway setting. See LLM_EVALUATION.md. |
| A4 | Critical | Review and submit | Pending | Owner checks the private contest form, demo, links and code, then submits manually. |
| A5 | High | Authorize a named staff identity | Pending | In Supabase Auth, use a staff account with server-assigned app_metadata. Verify role restrictions and Realtime with two sessions. |
| A6 | Critical | Maintain judging-period access | Pending | Check Railway trial and available free resources. Do not assume always-on service. See COST_REPORT.md. |
| A7 | Optional | Hosted error reporting | Disabled | Supply a privacy-reviewed Sentry DSN only if needed. Structured logs and health checks already work. |

## USER ACTION REQUIRED

**A1 and A4 · AccioJob · Critical**  
Only the participant can verify private rules and submit. Open the official portal, select Round 2 and compare the requirements and final date with the worksheet. Allow 5–10 minutes using participant access. No payment is required for this review. Save confirmation privately after submitting. The running app is available for review meanwhile.

**A3 · Inference · High**  
With an existing [Gemini](https://aistudio.google.com/apikey), [Groq](https://console.groq.com/keys) or [OpenAI](https://platform.openai.com/api-keys) account, configure a permitted API key only in the private environment. Allow 2–5 minutes. Confirm key presence without printing the value. Review pricing and data retention first. Leave paid access disabled. The app continues in local mode until a benchmark justifies a provider profile.

**A5 and A6 · Hosting · High**  
Use [Supabase](https://supabase.com/dashboard) project administrator access to provision a staff account, and [Railway](https://railway.com/) workspace access to inspect usage before trial expiry. Allow 10 minutes. No paid upgrade is included. Confirm a staff login, a realtime update and healthy worker before relying on the service for extended judging. The private sandbox judge code and the guest demo work separately.
