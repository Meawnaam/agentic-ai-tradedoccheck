# Case `case_02_discrepancies` -- HOLD

This shipment is currently on HOLD due to multiple high-severity discrepancies, including arithmetic errors and an incorrect total on the invoice, a quantity mismatch for 'Frozen Shrimp 16/20' between the invoice and packing list, and a 7.4% gross weight difference between the packing list and bill of lading. Additionally, a low-severity discrepancy was noted regarding a minor spelling variation between the seller's name on the invoice and the shipper's name on the bill of lading.

## Documents read

- **bill_of_lading** `bill_of_lading.pdf` via rules
- **invoice** `commercial_invoice.pdf` via rules
- **packing_list** `packing_list.pdf` via rules

## Findings

| Severity | Code | Issue | Expected | Actual | Suggested action |
|---|---|---|---|---|---|
| HIGH | INV_ARITHMETIC | Invoice line 3 (Canned Tuna in Oil): qty x unit price != amount | 2500.0 | 2600.0 | Ask the seller to reissue the invoice with correct line amount. |
| HIGH | INV_TOTAL | Invoice total does not equal the sum of its line amounts | 14700.0 | 14600.0 | Ask the seller to correct the invoice total. |
| HIGH | QTY_MISMATCH | Quantity differs for 'Frozen Shrimp 16/20' | 1000.0 | 900.0 | Confirm actual shipped quantity; short/over shipment affects payment. |
| HIGH | GW_MISMATCH | Gross weight differs between packing list and B/L (7.4%) | 2150.0 | 2310.0 | Request a weighbridge / VGM certificate to confirm the true weight. |
| LOW | PARTY_SHIPPER | Seller vs shipper: names differ (similarity 95%) | Siam Seafood Export Co., Ltd. | Siam Sea Food Exports Ltd. | Likely a spelling variation; confirm and amend the B/L if the L/C requires exact match. |

## Investigation (rules (LLM failed: HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. Spikes in de))

Decision HOLD: 5 issue(s), 4 high severity. Documents must be corrected before release.

**Root causes**

- Invoice line 3: amount 2600.0 but qty x price = 2500.0.
- Invoice total 14600.0 does not match the sum of line amounts 14700.0.
- 'Frozen Shrimp 16/20': invoice qty 1000.0 vs packing list 900.0 (value at stake 850.00).
- Gross weight differs by 160.0 kg (7.44%).
- Name spelled differently: 'Siam Seafood Export Co., Ltd.' vs 'Siam Sea Food Exports Ltd.'.

**Actions**

1. Seller: reissue the commercial invoice with corrected amounts.
1. Shipper: confirm the quantity actually loaded; seller to amend invoice or packing list accordingly.
1. Shipper: provide the VGM / weighbridge certificate.
1. Forwarder: request a B/L amendment if the L/C needs an exact name match.

**Tools called by the agent (8):** list_findings > recheck_invoice_line > recheck_invoice_line > recheck_invoice_line > compare_items > compare_quantities > compare_parties > submit_report

**Draft email to shipper**

```text
Subject: Document corrections required for your shipment

Dear Shipper,

During our document check we found the following items that need your confirmation or correction:

1. Correct invoice line 3 amount to 2,500.00.
2. Reissue the invoice with a corrected total.
3. Confirm the shipped quantity of Frozen Shrimp 16/20.
4. Confirm the verified gross mass and align the packing list and B/L.
5. Make the party name on the B/L read 'Siam Seafood Export Co., Ltd.'.

Please send the corrected documents at your earliest convenience so we can proceed with customs clearance.

Best regards,
Trade Documentation Team
```

## Workflow

Engine: langgraph | LLM: gemini:gemini-3.5-flash-lite | Path: ingest -> classify -> extract -> validate -> decide -> investigate -> report

## Agent trace

1. `Orchestrator` read: bill_of_lading.pdf: 324 chars, 0 table(s)
1. `Orchestrator` read: commercial_invoice.pdf: 409 chars, 1 table(s)
1. `Orchestrator` read: packing_list.pdf: 360 chars, 1 table(s)
1. `ClassifierAgent` classify: bill_of_lading.pdf -> bill_of_lading (rules)
1. `ClassifierAgent` classify: commercial_invoice.pdf -> invoice (rules)
1. `ClassifierAgent` classify: packing_list.pdf -> packing_list (rules)
1. `ExtractorAgent` extract: bill_of_lading.pdf: 10 fields, missing=none
1. `ExtractorAgent` extract: commercial_invoice.pdf: 8 fields, missing=none
1. `ExtractorAgent` extract: packing_list.pdf: 7 fields, missing=none
1. `ValidatorAgent` validate: 5 finding(s): GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, PARTY_SHIPPER, QTY_MISMATCH
1. `ReporterAgent` decide: HOLD
1. `InvestigatorAgent` investigate: rules (LLM failed: HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. Spikes in de): 8 tool call(s) -> list_findings > recheck_invoice_line > recheck_invoice_line > recheck_invoice_line > compare_items > compare_quantities > compare_parties > submit_report
1. `ReporterAgent` report: summary written
