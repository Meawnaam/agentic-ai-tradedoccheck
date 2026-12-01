# Evaluation results

LLM for `full` and `llm_only`: gemini gemini-3.5-flash-lite. Cases: 5. Repeats per case: 3.

| System | Cases scored | Precision | Recall | F1 | Decision acc. | Stable cases | Mean s/shipment | LLM calls | Tokens in / out | USD/shipment |
|---|---|---|---|---|---|---|---|---|---|---|
| rules | 5/5 | 0.92 | 1.00 | 0.96 | 80% | 5/5 | 0.05 | 0.0 | 0 / 0 | n/a |
| full | 5/5 | 1.00 | 1.00 | 1.00 | 100% | 5/5 | 6.62 | 4.1 | 6947 / 395 | n/a |
| llm_only | 5/5 | 1.00 | 0.83 | 0.91 | 80% | 3/5 | 2.29 | 1.0 | 843 / 139 | n/a |

## rules: per case

| Case | Truth | Found | Missed | Extra | Decision (expected) | Stable |
|---|---|---|---|---|---|---|
| case_01_clean | - | - | - | - | AUTO_PASS (AUTO_PASS) | yes |
| case_02_discrepancies | GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, PARTY_SHIPPER, QTY_MISMATCH | GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, PARTY_SHIPPER, QTY_MISMATCH | - | - | HOLD (HOLD) | yes |
| case_03_missing_bl | HS_INVALID, INVREF_MISMATCH, MISSING_DOC | HS_INVALID, INVREF_MISMATCH, MISSING_DOC | - | - | HOLD (HOLD) | yes |
| case_04_dates_and_parties | DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH | DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH | - | - | HOLD (HOLD) | yes |
| case_05_unusual_labels | - | MISSING_FIELD | - | MISSING_FIELD | REVIEW (AUTO_PASS) | yes |

## full: per case

| Case | Truth | Found | Missed | Extra | Decision (expected) | Stable |
|---|---|---|---|---|---|---|
| case_01_clean | - | - | - | - | AUTO_PASS (AUTO_PASS) | yes |
| case_02_discrepancies | GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, PARTY_SHIPPER, QTY_MISMATCH | GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, PARTY_SHIPPER, QTY_MISMATCH | - | - | HOLD (HOLD) | yes |
| case_03_missing_bl | HS_INVALID, INVREF_MISMATCH, MISSING_DOC | HS_INVALID, INVREF_MISMATCH, MISSING_DOC | - | - | HOLD (HOLD) | yes |
| case_04_dates_and_parties | DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH | DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH | - | - | HOLD (HOLD) | yes |
| case_05_unusual_labels | - | - | - | - | AUTO_PASS (AUTO_PASS) | yes |

## llm_only: per case

| Case | Truth | Found | Missed | Extra | Decision (expected) | Stable |
|---|---|---|---|---|---|---|
| case_01_clean | - | - | - | - | AUTO_PASS (AUTO_PASS) | yes |
| case_02_discrepancies | GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, PARTY_SHIPPER, QTY_MISMATCH | GW_MISMATCH, INV_ARITHMETIC, INV_TOTAL, QTY_MISMATCH | PARTY_SHIPPER | - | HOLD (HOLD) | NO |
| case_03_missing_bl | HS_INVALID, INVREF_MISMATCH, MISSING_DOC | HS_INVALID, INVREF_MISMATCH | MISSING_DOC | - | REVIEW (HOLD) | NO |
| case_04_dates_and_parties | DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH | DATE_ORDER, NW_GT_GW, PARTY_CONSIGNEE, PKG_MISMATCH | - | - | HOLD (HOLD) | yes |
| case_05_unusual_labels | - | - | - | - | AUTO_PASS (AUTO_PASS) | yes |
