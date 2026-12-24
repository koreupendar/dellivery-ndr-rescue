# Recovery pilot | Discovery

A failed delivery is time-sensitive. The client reports that about 18% of first COD attempts fail. Forty desk staff in Gurugram call from a spreadsheet and reach about 35%, often after the return decision. A return costs the brand ₹150–200 in freight. Shoppers need a quick way to fix the problem in their own language. Couriers need one reliable instruction for the next run. Brands need a record of what was promised.

## Evidence from v1.1

The pack contains 2,000 distinct events across ten brands. Of these, 757 customers could not be reached, 462 had address problems, 270 requested future delivery, 266 refused and 245 lacked cash. These are recorded reasons, not proof of intent. The 300 labeled conversations include 21 silent customers. Synthetic examples do not establish a baseline conversion rate.

## Proposed workflow

Use the TMS as the source of shipment truth. Recheck webhook hints against the paginated feed. Recover missed events by polling. Open one web chat per event. Prioritize the recorded issue, offer language changes and hand off on request. Collect a valid date and slot, serviceable address or prepaid preference. Confirm the exact change before a write. Read back the result. A refusal needs explicit confirmation too. After silence, send one reminder and route to the desk. STOP suppresses contact immediately.

The desk can inspect messages, claim cases and hand them back. The supervisor needs elapsed time, unresolved writes and counts separated by outcome. A booked slot is an intermediate outcome. Payment-link issuance proves no settlement.

## Scope and launch

No alternate recipient, geocoding, free delivery, incentives, refund promises or card collection. Web chat is a simulated contact channel. Opening a session does not prove reach. Real messaging, payment settlement and verified delivery attribution require upstream evidence.

Start with a shadow feed and compare every case with the desk. Next enable one brand under supervision, checking the first writes against timelines and reviewing escalations daily. Pause automation on duplicate bookings, privacy incidents or contact after opt-out. Widen the cohort only after reviewing backlog, failure rates and language-specific errors.

Track first contact within 30 minutes, median resolution under two hours, successful reattempts above 70% and pilot RTO below 24% from 31% after four weeks. Use completed shipments for delivery outcomes. Report cost per confirmed rescue against the ₹10 finance discussion point only with attributable costs and final outcomes. Validate the proposed reminder timing with operations.

Sources include pilot v1.1 client brief, kickoff, feed and conversation labels, plus the [sandbox contract](https://d2fx6o52qv8n2b.cloudfront.net/).
