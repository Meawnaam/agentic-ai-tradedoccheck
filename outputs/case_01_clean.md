# Case `case_01_clean` -- PASS

All cross-document checks passed. No manual review needed.

## Documents read

- **bill_of_lading** `bill_of_lading.pdf` via rules
- **invoice** `commercial_invoice.pdf` via rules
- **packing_list** `packing_list.pdf` via rules

## Findings

_None._

## Workflow

Engine: langgraph | LLM: gemini:gemini-3.5-flash-lite | Path: ingest -> classify -> extract -> validate -> decide -> report

## Agent trace

1. `Orchestrator` read: bill_of_lading.pdf: 327 chars, 0 table(s)
1. `Orchestrator` read: commercial_invoice.pdf: 409 chars, 1 table(s)
1. `Orchestrator` read: packing_list.pdf: 362 chars, 1 table(s)
1. `ClassifierAgent` classify: bill_of_lading.pdf -> bill_of_lading (rules)
1. `ClassifierAgent` classify: commercial_invoice.pdf -> invoice (rules)
1. `ClassifierAgent` classify: packing_list.pdf -> packing_list (rules)
1. `ExtractorAgent` extract: bill_of_lading.pdf: 10 fields, missing=none
1. `ExtractorAgent` extract: commercial_invoice.pdf: 8 fields, missing=none
1. `ExtractorAgent` extract: packing_list.pdf: 7 fields, missing=none
1. `ValidatorAgent` validate: 0 finding(s): 
1. `ReporterAgent` decide: AUTO_PASS
1. `ReporterAgent` report: summary written
