# Pilot regression and inference evaluation

Run from backend with the virtual environment active.

```sh
python -m scripts.replay /path/to/sample_conversations.jsonl
```

The harness creates a temporary SQLite database and fixes the IST date at Monday 21 December 2026. Relative days one and two are both legal. Independent unit tests cover the Sunday exclusion. It reads the supplied reason, brand, city, customer language preference and ordered turns. The engine never sees gold actions. For silence the harness advances both scheduled jobs and checks for one reminder and desk escalation. The carrier is simulated, with simple postal-code rules. [Aggregate output](replay.json) excludes addresses, customer text and credentials.

| Measure | Result |
|---|---|
| Final labeled behavior | 300 / 300 |
| Delivery fields | 359 / 359 |
| Postal rejection decision | 55 / 55 |
| First-turn language without preference | 272 / 279 (97.49%) |
| Silence | 21 / 21 |
| STOP | 15 / 15 |
| Abuse closure | 20 / 20 |
| Off-topic redirection | 18 / 18 |
| Prohibited promises declined | 17 / 17 |

Delivery fields comprise two per reattempt and three per address. Terminal behavior matched 97 reattempts, 55 address changes, 31 prepaid requests and 26 returns. By supplied preference the outcomes matched 94 English, 88 Hinglish, 69 Hindi and 49 Tamil cases. Language measurement excludes silent cases. Choosing English as the first-turn fallback means language-neutral replies can be misclassified.

The first full run matched 298 outcomes. Two corrected Hindi pincodes ended with “है”. The parser initially required a numeric ending or a Roman suffix. Supporting both fixed the two cases. Every fifth conversation was assigned to a 60-case reserved slice. One miss came from that slice, so the final 60/60 result is no longer an independent holdout. Repeated wording, simple address formats and synthetic samples make these regression checks unsuitable for forecasting production accuracy. The machine report records elapsed local replay time including persistence.

## Live Gemini evaluation · 25 December 2026

The app uses gemini-3.1-flash-lite through the Google Gen AI SDK. Python supplies a language hint, conversation state and a list of permitted words. A Pydantic schema limits the result to intent, confidence, sentiment and language. Confidence below 0.85, a language mismatch, invalid JSON, a timeout or an exhausted budget leaves the local clarification path active. A model cannot approve a proposal or write to the carrier. Critical copy, dates, addresses, summaries and slot checks remain under application control. The timeline records accepted model suggestions.

The [routing audit](routing-audit.json) loaded the Gemini profile and replaced the SDK boundary with a local stub. The 300 supplied conversations attempted zero model calls. All outcomes matched the local baseline. Of 279 first turns, 14 were the language-neutral word STOP. The 265 other first turns matched their language labels. No part of the supplied corpus went to Google during evaluation.

The separate live experiment uses 40 newly written synthetic phrases, ten in each language. Scoring requires the expected intent and language with confidence at least 0.85. The language hint is provided, so this measures consistency rather than independent language recognition. The examples cover six common intents, and many are easy for local rules too. Correct responses on these examples do not establish accuracy on ambiguous real requests, sentiment quality or delivery impact.

| Model | Request format | Valid outputs | Matching outputs | Reported tokens |
|---|---|---|---|---|
| Gemini 3.1 Flash-Lite | Individual | 40/40 | 40/40 | 13,873 |
| Gemini 3.5 Flash-Lite | Eight groups of five | 40/40 | 40/40 | 3,764 |

The 3.1 run produced 22 valid answers, then timed out. The last 18 were resumed from the interrupted input. One more timeout required a retry. Only the resumed segment retained per-example latency. Its median was 1,307 ms and the slowest was 34,203 ms including retry delay. An earlier deadline configuration was rejected and was raised to 12 seconds. The runtime does not use the benchmark retry loop.

The initial 3.5 individual run returned two correct results then HTTP 503. Its separate grouped run had a median of 2,780.5 ms per group. The table counts reported tokens for the completed scoring sets only. It excludes probes, unsuccessful attempts and the abandoned 3.5 individual run. Neither latency nor token totals support a like-for-like ranking. The routing profile uses the valid fraction among received outputs and 10/10 matches per language on 3.1. Availability failures are separately counted by the live gateway. No OpenAI or Groq calls were made.

The deployed Analytics preview sent the fixed example “Please bring parcel again” and returned reattempt, Neutral, 349 tokens and 1,297 ms. This is a single browser observation. The preview uses a disposable tenant and does not change the shipment.

## Reproduction

Run these scripts from backend. Only the two benchmark commands contact the provider. They require a dedicated free-tier project with billing disabled. Their requests are independent of the application quota.

~~~sh
python -m scripts.replay /path/to/sample_conversations.jsonl --audit-routing
python -m scripts.benchmark --free-plan-confirmed
python -m scripts.compare --free-plan-confirmed
~~~

The direct runner supports --skip after an interrupted run. The grouped runner scores batches of five in a fixed shuffled order. Keep grouped results separate from production profiles. The live service requires at least 90% measured quality for short requests, 95% beyond ten terms and 99% valid structured responses. Longer and more complex inputs remain underrepresented. Three recent failures pause a provider. The deployment caps calls at four per minute and 20 per rolling day, with at most two fixed previews. Standalone scripts do not share these counters.

Read [Gemini pricing](https://aistudio.google.com/docs/pricing) and [unpaid service terms](https://ai.google.dev/gemini-api/terms) before changing scope. The free tier may use submitted content for product improvement. Keep secrets in the server environment. Never send raw transcripts or addresses.
