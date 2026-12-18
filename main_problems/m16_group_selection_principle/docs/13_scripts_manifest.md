# docs/13 — 腳本清冊（scripts manifest）

**用途**: 每一支腳本 ↔ 其資料產物 ↔ 對應文檔節。任何人要核／重跑，由此表入手。
**日期**: 2026-11-30 ｜ **腳本數**: 37（正典推導 21 ＋ GAP 8 ＋ 審計基建 8）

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
| `17_premise_weakening.py` | `run_17.log`、`17_premise.json` | `docs/17`（OB2 前提降級） |
| `18_ob1_identification_scope.py` | `run_18.log`、`18_ob1.json` | `docs/18`（OB1 降級） |
| `19_ob10_mean_and_balance.py` | `run_19.log`、`19_ob10.json` | `docs/19`（OB10 機制 ＋ 門檻反證） |
| `20_ob9_deep_count_window.py` | `run_20.log`、`20_ob9.json` | `docs/20`（OB9 窗定位） |
| `21_band_structure_derivation.py` | `run_21.log`、`21_band.json` | `docs/21`（帶結構推導；OB10 閉合） |
| `22_ob11_anchor_dissolution.py` | `run_22.log`、`22_ob11.json` | `docs/22`（OB11 消解） |
| `23_ob4_spectrum_load_bearing.py` | `run_23.log`、`23_ob4.json` | `docs/23`（OB4 承重判定） |
| `24_ob3_family_count_window.py` | `run_24.log`、`24_ob3.json` | `docs/24`（OB3 窗口預測） |
| `25_ob3_member_count_derivation.py` | `run_25.log`、`25_ob3k.json` | `docs/25`（k=3 推論） |
| `26_r9_rung_and_caxis.py` | `run_26.log`、`26_r9.json` | `docs/27`（R9：rung 三讀／C 窗／k 窗） |
| `27_ob12_representability.py` | `run_27.log`、`27_ob12.json` | `docs/29`（R10：OB12 可解性） |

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
④ 本清冊之腳本數（37）每新增一支即需 append-only 更新節（勿改原行）。
```

## §5 更新節

```
2026-11-30  首版：23 支；同日追加 14×2 ⟹ 25 支（M16-2 升格）；12-03 追加 15×2 ⟹ 27 支（NA-5）；同日 16 ⟹ 28 支（OB8）；17 ⟹ 29 支（OB2）；18 ⟹ 30 支（OB1）；19 ⟹ 31 支（OB10）；20 ⟹ 32 支（OB9）；21 ⟹ 33 支（帶結構）；22 ⟹ 34 支（OB11 消解）；23 ⟹ 35 支（OB4 承重）；24 ⟹ 36 支（OB3 窗口）；25 ⟹ 37 支（k=3 推論）（正典 9 ＋ GAP 6 ＋ 基建 7 之去重計法見 §1–§3）；
            新增 scripts/12（M18 裁決）、13（M3 σ 慣例）與 docs/11、12、13。
```

```
2026-12-04 收尾輪（八步協議）：
  ① 計數更正（append-only，原 §1–§3 行不改）：
     §3 表之「L2 18 檢查、69 derived keys」→ 實為 18 檢查、**102 derived keys**（新增 docs/16–25 之 OB 鍵集，見 scripts/l2 §3′）
     §3 表之「L3 64 claims」→ 實為 **103 檢查／22 份 docs**（CLAIMS 已由 10 份擴至 22 份：加 docs/11、15–25）
     §3 表之「L1 雙跑（13 支）」→ 實為 **28 支**
     §3 表之「audit 33 檢查」→ 實為 **36 檢查**（新增 A13a/b/c：fence 成對／無「```|」黏行／無整行重複表列）
  ② 探針 → 落成支對照（本記錄無 oneoff／probes 目錄；全部探針已升為正典支）：
     `python3 -c` 掃 C=1..300 求唯一窗（B=4）        → `scripts/24_ob3_family_count_window.py`（§A）
     `python3 -c` 掃 B=2..8 求窗是否 B-無關           → `scripts/24`（§B）
     `python3 -c` 逐 k 掃 k=1..8（C=60）              → `scripts/25_ob3_member_count_derivation.py`（§B）
     `python3 -c` 求 k=4 首現 C                        → `scripts/25`（§C）
     `python3 -c` 檢查 survivors() co_names 是否含 γ   → `scripts/23`（§C）
  ③ 新增/改動支：無新增支（仍 37）；`l2_independent_verify.py` 加 §3′ OB 鍵集；
     `l3_doc_crosscheck.py` 加 docs/11,15–25 claims；`10_audit_verify.py` 加 A13。
```

```
2026-12-16 R9 加固輪（預註冊 docs/26 → 結果 docs/27）：
  新增支：scripts/26_r9_rung_and_caxis.py（22/22 PASS；CORE_PY 38 支、L1 雙跑 29 支）
  新增 docs：26_prereg_round9.md（凍結於計算前）、27_r9_results.md
  L2：新增 §3″ 十鍵（rung_interior/nonzero/orbits、c_win_lo/hi、c_tie_next、kmax_c60/c120、p_c120/c840）
      ⟹ derived keys 104 → 114；檢查仍 18，FAIL 0
  L3：CLAIMS 加 docs/27 十條（含 scale=100 之兩個機率）⟹ 檢查 106 → 117／docs 21 → 22
  audit：CORE_PY／PRODUCER 加 26；run_chain 加第 26 步；檢查仍 36
  狀態：本輪零新輸入；OB12 仍 🔴（唯一缺口 = D=420 之絕對值）
```

```
2026-12-16 R10（OB12 可解性；預註冊 docs/28 → 結果 docs/29）：
  scripts/27（事實 6/6；預測 3 HIT／2 MISS）⟹ CORE_PY 39 支、L1 雙跑 30 支
  L2 §3‴ 四鍵（rep420_mul／rep420_no5／cov_mult_400_440／cov_add_400_440）⟹ keys 114 → 118
  L3 +docs/29 三條 ⟹ 檢查 117 → 121／docs 22 → 23
  判：OB12 🟡 arithmetic-only；禁區新增兩條（禁 3·4·5·7 作導出、禁加法湊數）
```
