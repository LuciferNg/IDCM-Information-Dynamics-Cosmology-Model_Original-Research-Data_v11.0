# docs/13 — 腳本清冊（scripts manifest）

**用途**: 每一支腳本 ↔ 其資料產物 ↔ 對應文檔節。任何人要核／重跑，由此表入手。
**日期**: 2026-11-30 ｜ **腳本數**: 28（正典推導 12 ＋ GAP 8 ＋ 審計基建 8）

---

## §1 正典推導腳本（L1 雙跑範圍）

| 腳本 | 產物 `data/` | 文檔 |
|:--|:--|:--|
| `01_arithmetic_reduction.py` | `run_01.log` | `docs/01`（L1–L4 算術歸約） |
| `03_variants_and_lookelsewhere.py` | `run_03.log`、`run_03_pairs.txt` | `docs/02 §3–4` |
| `05_candidate_principles.py` | `run_05.log` | `docs/03 §3` |
| `06_minimum_cost_principle.py` | `run_06.log` | `docs/05` |
| `07_variational_axiom_attack.py` | `run_07.log` | `docs/06` |
| `08_mf1prime_mf2_attack.py` | `run_08.log` | `docs/07` |
| `09_mf1prime_dissolution.py` | `run_09.log` | `docs/08` |
| `12_m18_faithfulness_adjudication.py` | `run_12.log`、`12_m18_adjudication.json` | `docs/11` |
| `13_m3_sigma_convention.py` | `run_13.log`、`13_m3_sigma.json` | `docs/12`（並修正 `docs/07`） |
| `14_m3_non_enumerative_uniqueness.py` | `run_14.log`、`14_m3_uniqueness.json`、`14_gap_raw.txt` | `docs/14`（M16-2 升格） |
| `15_na5_potential_symmetry.py` | `run_15.log`、`15_na5.json`、`15_gap_raw.txt` | `docs/15`（NA-5 裁決） |
| `16_ob8_w_representation.py` | `run_16.log`、`16_ob8.json` | `docs/16`（OB8 判結） |

## §2 GAP 掃描腳本（`data/gap/root`，版本釘見 `scripts/gap_setup.sh`）

| 腳本 | 產物 | 文檔 | 備註 |
|:--|:--|:--|:--|
| `00_gap_named_degrees.g` | `run_00_named_degrees.log` | `docs/02`、`docs/03` | 具名群維數權威讀出 |
| `02_gap_full_scan.g` | `run_02_scan_all_500.txt`（92,570 行） | `docs/02` | 11 分片並行；md5 `3dfd5d214f279707fba4390eb42b00e8` |
| `02b_chunk_driver.py` | `data/chunks/scan_*.g`（git 忽略） | `docs/02` | 分片生成器 |
| `02c_order_counts.g` | `order_counts.txt` | `docs/02` | 各階群數 |
| `04_gap_alternative_principles.g` | `run_04_gap_alt.log` | `docs/03` | 單群／perfect 替代原理 |
| `12_gap_m18_facts.g` | （`run_12.log` 內） | `docs/11` | 由 `scripts/12_m18…py` 呼叫 |
| `14_gap_m3_uniqueness.g` | `14_gap_raw.txt` | `docs/14` | 由 `scripts/14_m3…py` 呼叫 |
| `15_gap_a5_12points.g` | `15_gap_raw.txt` | `docs/15` | 由 `scripts/15_na5…py` 呼叫 |

## §3 審計基建（不計入推導 claim）

| 腳本 | 產物 | 用途 |
|:--|:--|:--|
| `l2_independent_verify.py` | `l2_independent_verify.json`、`run_l2.log` | L2 獨立重推導（18 檢查、69 derived keys） |
| `l3_doc_crosscheck.py` | `l3_doc_crosscheck.json`、`run_l3.log` | L3 文檔交叉核（64 claims） |
| `10_audit_verify.py` | `audit_verify.json`、`run_audit.log` | 六項核對 ＋ 機器閘（33 檢查） |
| `11_l1_reproducibility.py` | `run_l1.json`、`run_l1.log` | L1 雙跑（13 支） |
| `run_chain.sh` | 各 `*_boot.log` | 全鏈驅動（L1→L2→L3→audit；`--heavy` 加全量掃描） |
| `gap_setup.sh` / `gap_run.sh` | `run_gap_setup.log` | GAP 部署／啟動（版本釘） |
| `run_02_parallel.sh` | `run_02_driver.log`、`scan_*.log` | 11 分片並行掃描驅動 |

## §4 缺口誠實聲明

```
① `data/gap/`（GAP 二進位，~500 MB）不入庫，由 gap_setup.sh 冪等重建（版本釘 gap 4.14.0-3 / smallgrp 1.5.4-2）。
② `data/chunks/`、`data/chunk_*.txt`、`data/backup/` 為中間物，git 忽略；合併檔 `run_02_scan_all_500.txt` 入庫作證據。
③ GAP 側 canonical log（run_00／order_counts／run_04）由 run_chain.sh 重生成；L1 另以 stdout byte-identical 雙跑核。
④ 本清冊之腳本數（28）每新增一支即需 append-only 更新節（勿改原行）。
```

## §5 更新節

```
2026-11-30  首版：23 支；同日追加 14×2 ⟹ 25 支（M16-2 升格）；12-03 追加 15×2 ⟹ 27 支（NA-5）；同日 16 ⟹ 28 支（OB8）（正典 9 ＋ GAP 6 ＋ 基建 7 之去重計法見 §1–§3）；
            新增 scripts/12（M18 裁決）、13（M3 σ 慣例）與 docs/11、12、13。
```
