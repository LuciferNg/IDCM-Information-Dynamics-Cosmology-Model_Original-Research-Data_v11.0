# logs/ MANIFEST — 腳本 → 日誌 → 數據 對照（權威）

> 用途：`logs/` 之檔名為**簡寫**（非腳本 stem），係 prereg doc 內已凍結之產出規格（`docs/06`／`docs/08`／`docs/10`／`docs/12`／`docs/15` §產出規格），
> 故**不改名**；本檔為唯一權威對照，`audit_chain.py` 之 `A18` 逐條核在場。
> 內部碼：`UY1`（本檔即其結案物）。

| # | 腳本（`scripts/`） | canonical log（`logs/`） | 數據（`data/`） | 檢核 |
|:-:|:--|:--|:--|:--:|
| 01 | `01_reproduce_fractions.py` | `01_reproduce.txt` | `01_reproduce.json` | 15/15 |
| 02 | `02_a5_module_and_graph.py` | `02_structure.txt` | `02_structure.json` | 16/16 |
| 03 | `03_ledger_single_source_scan.py` | `03_scan.txt` | `03_scan.json` | 8/8 |
| 04 | `04_label_audit.py` | `04_label.txt` | `04_label_audit.json` | 6/6 |
| 05 | `05_branch_invariance.py` | `05_branch.txt` | `05_branch.json` | 14/14 |
| 06 | `06_r3_rigidity.py` | `06_rigidity.txt`（首跑留檔：`06_rigidity_run1_withfail.txt`） | `06_rigidity.json` | 7/7 |
| 07 | `07_r4_b_source.py` | `07_b_source.txt` | `07_b_source.json` | 7/7 |
| 08 | `08_r5_label_assignment.py` | `08_label.txt` | `08_label.json` | 5/5 |
| 09 | `09_ux3_frustration_theorem.py` | `09_ux3_frust.txt` | `09_ux3_frust.json` | 9/9 |
| 10 | `10_ux4_isotypic_spectrum.py` | `10_ux4_iso.txt` | `10_ux4_iso.json` | 15/15 |
| 11 | `11_ux7_sensitivity.py` | `11_ux7.txt` | `11_ux7.json` | 7/7 |
| 12 | `12_ux1_augmentation.py` | `12_ux1_augment.txt` | `12_ux1_augment.json` | 8/8 |
| 13 | `13_uz2_face_parity.py` | `13_uz2_parity.txt` | `13_uz2_parity.json` | 6/6 |
| 14 | `14_uz1_cubic_check.py` | `14_uz1_cubic.txt` | `14_uz1_cubic.json` | 7/7 |
| 15 | `15_uz3_algebra.py` | `15_uz3_algebra.txt` | `15_uz3_algebra.json` | 5/5 |
| 16 | `16_uz3_family.py` | `16_uz3_family.txt` | `16_uz3_family.json` | 7/7 |

審計腳本（非 L1，不計入 109 檢核）：

| 腳本 | log | data |
|:--|:--|:--|
| `l1_reproducibility.py` | `l1_reproducibility.txt` | `l1_reproducibility.json` |
| `l2_independent_verify.py` | `l2_independent_verify.txt` | `l2_independent_verify.json` |
| `l3_doc_crosscheck.py` | `l3_doc_crosscheck.txt` | `l3_doc_crosscheck.json` |
| `audit_chain.py` | `audit_chain.txt` | `audit_chain.json` |

約定：日誌以覆寫方式更新（每次重跑覆蓋同一檔）；`*_run1_withfail.txt` 類為**首跑留檔，永不覆寫、永不刪除**。
