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

## Provider evaluation still outstanding

Zero remote calls, zero provider tokens and no billed inference occurred. No model was selected. Structured response rate, multilingual provider accuracy, real provider latency and cost per verified delivery are unmeasured. Do not describe these replay results as a language-model benchmark. Tests inject malformed JSON and a provider timeout. They check refusal to confirm an action and adherence to the call limit.

For an approved provider, verify availability, data handling, model identifiers and account pricing in the [Gemini](https://ai.google.dev/gemini-api/docs/models), [OpenAI](https://platform.openai.com/docs/models) or [Groq](https://console.groq.com/docs/models) catalog. Configure the provider's API key and model privately. The router additionally requires LLM_APPROVED, LLM_PROFILES, LLM_DAILY_CALLS and LLM_DAILY_USD. Each provider profile contains a quality map per language, valid response fraction, priority and a conservative maximum dollar cost per call. The app requires quality of at least 0.90 for short requests or 0.95 for longer requests and validity of at least 0.99. Never invent a performance profile to enable routing.

Run a fresh blinded, consent-reviewed benchmark of sanitized terms before enabling a provider. Include contradictions, unsafe requests, wrong-language scripts, invalid pincodes and lost acknowledgments. Compare accuracy by class, per-language calibration, valid structured output, follow-up quality, P95 latency, tokens and cost. The current inference boundary handles advisory intent and sentiment. Natural replies, confirmation and summaries are template or state driven. No generative response or summary quality claim is made.
