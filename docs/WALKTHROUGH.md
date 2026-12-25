# Twenty-minute walkthrough

| Minutes | Demonstration |
|---|---|
| 0–2 | Explain the spreadsheet bottleneck, the client's reach problem and why duplicate attempts penalize couriers. Distinguish the four-week targets from measured results. |
| 2–5 | Open Explore demo. Choose the first waiting shipment, then Customer chat. Type “kal shaam” or select an available day. Change your mind once. Confirm the new slot. Show the action evidence and explain that demo writes are simulated. |
| 5–7 | Use another case for a correction. Enter a five-digit pincode, replace it and confirm the complete address. Show a separate reschedule proposal. Explain the payment pending state. |
| 7–9 | Ask for help, claim the case, send an agent message and resume automation. Demonstrate STOP on a disposable example. Show the escalation filter, export and brand settings. |
| 9–12 | Show the live sandbox through the private judge login. Explain the paging cursor, callback hints, nullable language and quota reservation. Use an authorized disposable test key only for a real booking. |
| 12–15 | Walk through engine.turn, queue and worker.dispatch. Explain the confirmation nonce, transaction, row lock, stable carrier idempotency header and read-back. |
| 15–17 | Explain role and tenant boundaries, encrypted fields, sanitized vocabulary, the Gemini suggestion and the safety checks. In the isolated demo open Analytics and run the fixed classifier example if quota remains. |
| 17–19 | Present replay.json and the live test report separately. Explain the two initial errors and why the reserved split cannot support a generalization claim. |
| 19–20 | Discuss trial hosting risk, assisted pilot rollout, verified delivery attribution and next steps. |

## Questions to practice

**An operations head reports the wrong date.** Pause automation for that case. Compare the exact customer proposal, version, selected IST date and carrier result. Explain what is verified. Ask the carrier team to resolve a confirmed conflict.

**What if a successful write times out?** The job first checks shipment evidence. If unresolved, it uses the original action ID on a bounded retry. A fresh ID could create another booking.

**Why restrict the model?** Customer text can be malicious or ambiguous. The classifier can propose an intent, while Python validates the request, confirms the parameters and checks carrier evidence. The model cannot confirm on the customer's behalf.

**What if the model is offline?** This build runs without remote inference. Clear actions remain usable, ambiguity prompts clarification and repeated misunderstanding reaches staff.

**Why exclude an alternate recipient?** The brief excludes it. It would require consent, identity and address safeguards outside this pilot.

**How would you measure first-week success?** Start with read-only shadow comparisons. Review opt-outs, duplicates and language-specific errors daily. Then enable one supervised brand. Track real contact, reattempt delivery and RTO on mature cohorts before calculating savings.

## Role-play with operations

“I understand the courier arrived at the wrong time. I’ll pause automation on this case and check the slot the customer approved, the time in India, the exact booking the carrier accepted and any later changes. I’ll show you where the records diverge. Before trying another booking, I’ll confirm the existing one with dispatch and ask the customer which available slot works. If multiple shipments are affected, we’ll pause that workflow and review the affected cohort.”

For week one, track unique customers reached through replies, time to first contact, handoffs, missed reminders, wrong slots, duplicate writes and messages after opt-out. Compare reattempt success and RTO rates only for mature shipments against comparable manual cases. Review the rates by language and failure reason before expanding.
