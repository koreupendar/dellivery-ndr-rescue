# AI usage disclosure

Codex implemented and tested the application with the owner's master brief and pilot pack. AI assistance included architecture, business rules, multilingual templates, UI, migration and deployment configuration, tests, documentation and error diagnosis. An earlier local project was inspected for context. Its release claims are not evidence for this build. A separate repository was created and tested from the new workspace.

At runtime the shipped experience uses local language heuristics, explicit state transitions and localized copy. backend/app/ai.py implements an optional, restricted SDK router for ambiguous inputs. The free-tier Gemini integration uses the Google Gen AI SDK with strict Pydantic validation. Synthetic examples were sent to Gemini 3.1 and 3.5 Flash-Lite. Only 3.1 is configured in the live router. No customer data went to an inference provider during regression. The sandbox and live endpoint checks used synthetic shipments.

Examples found during verification include the missing preferred-language field in the feed and a Hindi pincode suffix. Both were corrected and regression tested. The author should review the final rules, explain the implementation in their own words and comply with the participant portal's disclosure requirements.
