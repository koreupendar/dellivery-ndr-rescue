# Release decision

The public sandbox can be reviewed now. Do not present it as a production customer system or submit it automatically. The requirements ledger identifies open items.

The live code release uses FastAPI and one worker thread on Railway, hosted PostgreSQL on Supabase, and React on Vercel. Read [test evidence](TEST_REPORT.md), [inference status](LLM_EVALUATION.md), [costs](COST_REPORT.md) and [submission instructions](SUBMISSION.md). No paid tier was selected. Owner decisions are listed in [human actions](HUMAN_ACTIONS.md).

On 25 December 2026 Railway deployed commit 26bd7d2. Vercel serves the matching preview interface. The private Gemini configuration is separate from the source. [GitHub workflow](https://github.com/koreupendar/dellivery-ndr-rescue/actions/runs/51725855479) covers the deployed code.
