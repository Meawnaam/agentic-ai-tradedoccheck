# Case `case_04_dates_and_parties` -- HOLD

การตรวจสอบเอกสารการขนส่งพบปัญหาสำคัญ 4 ประการ ได้แก่ น้ำหนักสุทธิใน Packing List มากกว่าน้ำหนักรวม, จำนวนหีบห่อระหว่าง Packing List (200 หีบ) และ B/L (190 หีบ) ไม่ตรงกัน, ชื่อ Consignee ใน B/L (Oceanic Imports Inc.) ไม่ตรงกับ Buyer ใน Invoice (Pacific Fresh Foods Inc.) และวันที่ส่งสินค้าลงเรือก่อนวันที่ออก Invoice เอกสารจึงอยู่ในสถานะ HOLD เพื่อรอให้ผู้ส่งสินค้าแก้ไขให้ถูกต้องครบถ้วน

## Documents read

- **bill_of_lading** `bill_of_lading.pdf` via rules
- **invoice** `commercial_invoice.pdf` via rules
- **packing_list** `packing_list.pdf` via rules

## Findings

| Severity | Code | Issue | Expected | Actual | Suggested action |
|---|---|---|---|---|---|
| HIGH | NW_GT_GW | Packing list: net weight is greater than gross weight | <= 2150.0 | 2200.0 | Impossible weights; ask the shipper to correct the packing list. |
| HIGH | PARTY_CONSIGNEE | Buyer vs consignee: names differ (similarity 35%) | Pacific Fresh Foods Inc. | Oceanic Imports Inc. | Different party. Do not release documents until clarified. |
| HIGH | PKG_MISMATCH | Number of packages differs between packing list and B/L | 200.0 | 190.0 | Recount cartons at the port; a mismatch can block customs clearance. |
| MEDIUM | DATE_ORDER | Goods shipped on board before the invoice date | >= 2026-10-12 | 2026-10-05 | Check dates for typos; late-issued invoices can be a compliance flag. |

## Investigation (llm (gemini:gemini-3.5-flash-lite))

การตรวจสอบเอกสารการขนส่งพบปัญหาสำคัญ 4 ประการ ได้แก่ น้ำหนักสุทธิใน Packing List มากกว่าน้ำหนักรวม, จำนวนหีบห่อระหว่าง Packing List (200 หีบ) และ B/L (190 หีบ) ไม่ตรงกัน, ชื่อ Consignee ใน B/L (Oceanic Imports Inc.) ไม่ตรงกับ Buyer ใน Invoice (Pacific Fresh Foods Inc.) และวันที่ส่งสินค้าลงเรือก่อนวันที่ออก Invoice เอกสารจึงอยู่ในสถานะ HOLD เพื่อรอให้ผู้ส่งสินค้าแก้ไขให้ถูกต้องครบถ้วน

**Root causes**

- Packing List มีข้อผิดพลาดในการคำนวณและระบุข้อมูลน้ำหนักสุทธิ (Net Weight 2,200 กก. มากกว่า Gross Weight 2,150 กก.) และจำนวนหีบห่อ (200 หีบ) ไม่ตรงกับ Bill of Lading (190 หีบ)
- ความไม่สอดคล้องกันของชื่อผู้ซื้อระหว่าง Commercial Invoice (Pacific Fresh Foods Inc.) และผู้รับสินค้าบน Bill of Lading (Oceanic Imports Inc.)
- ความผิดพลาดทางวันที่ โดยวันที่ลงเรือ (On Board Date: 2026-10-05) เกิดขึ้นก่อนวันที่ออก Commercial Invoice (2026-10-12)

**Actions**

1. ประสานงานกับ Shipper เพื่อแก้ไข Packing List ให้ถูกต้อง (แก้ไข Net Weight รวมเป็น 1960 กิโลกรัม และจำนวนหีบห่อให้ตรงกับ B/L หรือแก้ไข B/L ให้ถูกต้อง)
1. ตรวจสอบและยืนยันชื่อ Buyer/Consignee ที่ถูกต้องระหว่าง Commercial Invoice (Pacific Fresh Foods Inc.) และ B/L (Oceanic Imports Inc.) เพื่อป้องกันปัญหาการรับสินค้าที่ปลายทาง
1. ขอให้ผู้ขายแก้ไขวันที่ใน Commercial Invoice หรือ B/L ให้ถูกต้องตามลำดับเวลา (วันที่ส่งสินค้าบนเรือต้องไม่ก่อนวันที่ออก Invoice)

**Tools called by the agent (9):** list_findings > compare_quantities > compare_parties > check_dates > list_documents > get_document > get_document > get_document > submit_report

**Draft email to shipper**

```text
Dear Siam Seafood Export Co., Ltd.,

We have reviewed the shipping documents for shipment INV-2026-0417 and found several critical discrepancies that require your immediate correction:

1. Packing List Weights: The net weight (2,200 kg) is currently listed as greater than the gross weight (2,150 kg). The sum of item net weights is 1,960 kg. Please correct the net weight figures.
2. Package Count Mismatch: The Packing List states 200 packages, whereas the Bill of Lading shows 190 packages. Please reconcile this count and issue a corrected document.
3. Consignee Name Mismatch: The Invoice is issued to "Pacific Fresh Foods Inc.", while the Bill of Lading shows "Oceanic Imports Inc.". Please confirm the correct buyer/consignee name.
4. Date Discrepancy: The Bill of Lading shows goods shipped on board on 2026-10-05, prior to the Commercial Invoice date of 2026-10-12. Please adjust the dates to reflect the correct chronological order.

Please provide the revised documents urgently to avoid customs clearance delays.

Best regards,
Documentation Team
```

## Workflow

Engine: langgraph | LLM: gemini:gemini-3.5-flash-lite | Path: ingest -> classify -> extract -> validate -> decide -> investigate -> report

## Agent trace

1. `Orchestrator` read: bill_of_lading.pdf: 323 chars, 0 table(s)
1. `Orchestrator` read: commercial_invoice.pdf: 409 chars, 1 table(s)
1. `Orchestrator` read: packing_list.pdf: 362 chars, 1 table(s)
1. `ClassifierAgent` classify: bill_of_lading.pdf -> bill_of_lading (rules)
1. `ClassifierAgent` classify: commercial_invoice.pdf -> invoice (rules)
1. `ClassifierAgent` classify: packing_list.pdf -> packing_list (rules)
1. `ExtractorAgent` extract: bill_of_lading.pdf: 10 fields, missing=none
1. `ExtractorAgent` extract: commercial_invoice.pdf: 8 fields, missing=none
1. `ExtractorAgent` extract: packing_list.pdf: 7 fields, missing=none
1. `ValidatorAgent` validate: 4 finding(s): DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH
1. `ReporterAgent` decide: HOLD
1. `InvestigatorAgent` investigate: llm (gemini:gemini-3.5-flash-lite): 9 tool call(s) -> list_findings > compare_quantities > compare_parties > check_dates > list_documents > get_document > get_document > get_document > submit_report
1. `ReporterAgent` report: summary written
