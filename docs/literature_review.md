# Literature review: existing solutions

Problem: checking that a Commercial Invoice, Packing List and Bill of Lading agree before a shipment is filed.

| Approach | Examples | Strengths | Limits for this project |
|---|---|---|---|
| Cloud document AI | Azure AI Document Intelligence, Google Document AI, Amazon Textract | Prebuilt invoice models, custom training, scales | Extracts per document. Cross-document checks, review workflow and integration are built by the team; consumption pricing |
| Trade-document platforms | Wove, Focal Methods, PaperEntry AI, iCustoms, VAO | Built for invoice / packing list / B/L, cross-checking, HS matching, ERP/TMS export | Commercial SaaS; check logic not inspectable (our assessment); access by demo or contract |
| Bank L/C examination AI | Newgen (agentic trade finance), MyWave | Checks against L/C terms and UCP 600, fraud signals, audit trail | Enterprise banking scope, requires an L/C |
| LLM workflow templates | n8n trade-document workflow | Quick to assemble, tolerant of layouts | LLM judges consistency itself: run-to-run variation, harder to audit (our assessment) |

## Research evidence

- Hamad Bin Khalifa University, *Digital Business* 5(2), 2025: AI can help with discrepancy detection, but full automation of L/C document examination is impractical because of regulatory and trust concerns; a hybrid AI-human approach is proposed.
- IEOM Society paper on AI in L/C document examination: reports fewer errors and shorter processing time, and notes that human intervention is still required for discrepancies.
- Docsumo, "What is document intelligence": single-document extraction cannot catch cross-document mismatches; checks across the set are needed.

## Gap and fit

| Need | How TradeDocCheck answers it |
|---|---|
| Cross-document checking that can be inspected | 15 deterministic checks in code, with expected vs actual for every finding |
| LLM where it helps, not where it risks inconsistency | LLM repairs unreadable fields and investigates; it never changes the decision |
| Human accountability | Officer approves, rejects or requests correction; decisions logged, overrides flagged |
| Fit for a course project | Open source, runs on a laptop, a local Ollama model (or Gemini or Claude) behind one interface, no API fee, synthetic data with ground truth |

Not claimed: we did not benchmark against the products above, and our test data is synthetic. Statements about vendors come from their public pages.

## Sources

- Azure AI Document Intelligence overview and reviews: https://us.fitgap.com/products/azure-ai-document-intelligence , https://www.g2.com/products/azure-ai-document-intelligence/reviews/azure-ai-document-intelligence-review-10198350
- Docsumo, document intelligence (API vs platform): https://www.docsumo.com/blog/what-is-document-intelligence
- Wove document reconciliation: https://wove.com/document-reconciliation
- Focal Methods: https://focal-methods.pages.dev/
- PaperEntry AI: Customs: https://deepcognition.ai/?p=11358
- iCustoms, AI document processing for trade: https://www.icustoms.ai/blogs/ai-document-processing-trade-invoices-waybills-packing-lists/
- VAO Customs Clearance AI (SAP): https://www.sap.com/uk/products/financial-management/partners/vao-labs-corporation-vao-customs-clearance-ai.html
- Newgen, agentic document processing for trade finance: https://newgensoft.com/solutions/tfdp
- MyWave, letter of credit agents: https://mywavecatalogue.manus.space/solutions/hire-to-retire
- HBKU, AI-driven transformation in trade finance (2025): https://elmi.hbku.edu.qa/en/publications/ai-driven-transformation-in-trade-finance-a-roadmap-for-automatin/
- IEOM Society, AI in L/C document examination: https://index.ieomsociety.org/index.cfm/item/50757
- n8n trade-document workflow template: https://n8n.io/workflows/13691
