# Case `case_03_missing_bl` -- HOLD

This shipment is currently on HOLD due to multiple compliance issues. Key findings include a missing bill of lading, a packing list invoice number mismatch (expected INV-2026-0417, actual INV-2026-0999), and an invalid 5-digit HS code on invoice line 1.

## Documents read

- **invoice** `commercial_invoice.pdf` via rules
- **packing_list** `packing_list.pdf` via rules

## Findings

| Severity | Code | Issue | Expected | Actual | Suggested action |
|---|---|---|---|---|---|
| HIGH | MISSING_DOC | Required document missing: bill_of_lading |  |  | Request the bill of lading from the shipper/forwarder. |
| HIGH | INVREF_MISMATCH | Packing list references a different invoice number | INV-2026-0417 | INV-2026-0999 | Verify the packing list belongs to this shipment. |
| MEDIUM | HS_INVALID | Invoice line 1: HS code '0306.1' has 5 digits (expected 6, 8 or 10) |  | 0306.1 | Confirm the correct HS classification before customs filing. |

## Investigation (rules (LLM failed: HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. Spikes in de))

Decision HOLD: 3 issue(s), 2 high severity. Documents must be corrected before release.

**Root causes**

- The bill of lading was not received with the shipment set.
- Packing list refers to invoice INV-2026-0999, not INV-2026-0417.
- HS code 0306.1 has 5 digits (chapter: Fish and crustaceans, molluscs and other aquatic invertebrates).

**Actions**

1. Forwarder: obtain the bill of lading before customs filing.
1. Shipper: confirm the packing list belongs to this shipment.
1. Officer: confirm the full HS code before the customs declaration.

**Tools called by the agent (5):** list_findings > list_documents > get_document > lookup_hs_code > submit_report

**Draft email to shipper**

```text
Subject: Document corrections required for your shipment

Dear Shipper,

During our document check we found the following items that need your confirmation or correction:

1. Please send the bill of lading for this shipment.
2. Reissue the packing list referencing invoice INV-2026-0417.
3. Provide the full HS code for the item coded 0306.1.

Please send the corrected documents at your earliest convenience so we can proceed with customs clearance.

Best regards,
Trade Documentation Team
```

## Workflow

Engine: langgraph | LLM: gemini:gemini-3.5-flash-lite | Path: ingest -> classify -> extract -> validate -> decide -> investigate -> report

## Agent trace

1. `Orchestrator` read: commercial_invoice.pdf: 408 chars, 1 table(s)
1. `Orchestrator` read: packing_list.pdf: 362 chars, 1 table(s)
1. `ClassifierAgent` classify: commercial_invoice.pdf -> invoice (rules)
1. `ClassifierAgent` classify: packing_list.pdf -> packing_list (rules)
1. `ExtractorAgent` extract: commercial_invoice.pdf: 8 fields, missing=none
1. `ExtractorAgent` extract: packing_list.pdf: 7 fields, missing=none
1. `ValidatorAgent` validate: 3 finding(s): HS_INVALID, INVREF_MISMATCH, MISSING_DOC
1. `ReporterAgent` decide: HOLD
1. `InvestigatorAgent` investigate: rules (LLM failed: HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. Spikes in de): 5 tool call(s) -> list_findings > list_documents > get_document > lookup_hs_code > submit_report
1. `ReporterAgent` report: summary written
