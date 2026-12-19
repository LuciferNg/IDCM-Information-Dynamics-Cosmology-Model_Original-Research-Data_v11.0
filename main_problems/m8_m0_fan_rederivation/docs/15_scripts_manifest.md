# M8 docs/15 — 腳本清冊（scripts manifest）＋ ① 步歸檔核

> **日期**：2026-11-30｜**依據**：八步協議 ①（腳本歸檔）
> **核證方法**：`ls` 磁碟 ＋ 每支腳本之產物 json/log 實存 ＋ `/home/wsl/idcm_ckpt/**` 全域掃 M8 探針

## §1 缺口聲明（先寫，避免下輪重做）

```
① `/home/wsl/idcm_ckpt/` 內 **零** M8 相關探針（實掃：*m8*/*M8* 0 命中；僅 m0_resid 屬他 pid）
② 記錄目錄內 `scripts/` 以外 **零** `.py`（`find . -name '*.py' -not -path './scripts/*'` 空）
③ 本輪移除 `scripts/__pycache__/`（bytecode，非源）
④ 本 session 之 **inline 探針**（`python3 -c`）共 4 組，其數字只落 docs（**不補寫 json** —— 事後補寫屬回溯污染）：
   · `N = 1/p = 2.950274597`（§二十·3；來源 `docs/06 §8` p 值）          ⟹ 【doc-only】
   · `ln 44`／`43ln2`／`N(r)` 五值（§二十一·2；Gemini 答覆算術核）        ⟹ 【doc-only】
   · Galois 7 軌 gcd 分類（§二十五·2；後由 `scripts/16 §3` 機核）          ⟹ 【已升正典】
   · `44/3 = 14.667`（§二十五·2；算術）                                   ⟹ 【doc-only】
```

## §2 正典腳本（L1 推導層，`scripts/[0-9][0-9]_*.py`）

| # | 腳本 | 產物 `data/` | 對應文檔 |
|:-:|:--|:--|:--|
| 01 | `01_fan_geometry.py` | `01_fan_geometry.json` | `docs/01`、`docs/02` |
| 02 | `02_two_chart_junction.py` | `02_two_chart_junction.json` | `docs/02`、`docs/03` |
| 03 | `03_m0_absolute_usage_audit.py` | `03_m0_absolute_usage_audit.json` | `docs/05` |
| 04 | `04_two_factor_decomposition.py` | `04_two_factor_decomposition.json` | `docs/05` |
| 05 | `05_hierarchy_reduction.py` | `05_hierarchy_reduction.json` | `docs/06` |
| 06 | `06_three_input_falsifiability.py` | `06_three_input_falsifiability.json` | `docs/07` |
| 07 | `07_target_shift_discriminating_power.py` | `07_target_shift_discriminating_power.json` | `docs/08` |
| 08 | `08_forcing_candidates.py` | `08_forcing_candidates.json` | `docs/09` |
| 12 | `12_count_family_blindtest.py` | `12_count_family.json` | `docs/10` |
| 13 | `13_nearest_diag.py` | `13_nearest_diag.json` | `docs/10 §3` |
| 14 | `14_step_ratio_scan.py` | `14_step_ratio.json` | `docs/11` |
| 15 | `15_operator_class.py` | `15_operator_class.json` | `docs/12` |
| 16 | `16_moment_ladder.py` | `16_moment_ladder.json` | `docs/13` |
| 17 | `17_trace_reconcile.py` | `17_trace_reconcile.json` | `docs/17`（本輪新增） |
| 18 | `18_ekchain_convention.py` | `18_ekchain_convention.json` | `docs/18`（本輪新增） |
| 19 | `19_pi_family.py` | `19_pi_family.json` | `docs/19`（π 族） |
| 20 | `20_n1_crosscheck.py` | `20_n1_crosscheck.json` | `docs/20`（N1 交叉核） |
| 21 | `21_n2_zone_alignment.py` | `21_n2_zone_alignment.json` | `docs/21`（N2 對齊） |
| 22 | `22_n3_m20_scope.py` | `22_n3_m20_scope.json` | `docs/22`（N3 M20 判準） |
| 23 | `23_dome_gate.py` | `23_dome_gate.json` | `docs/23`（穹頂閘預檢） |
| 24 | `24_handoff_verify.py` | `24_handoff_verify.json` | `docs/25`（入向回執機核） |
| 25 | `25_inbound_adjudication.py` | `25_inbound_adjudication.json` | `docs/27`（入向裁定機核） |
| 26 | `26_sumdiff_family.py` | `26_sumdiff_family.json` | `docs/27 §10`（和差族補測） |
| 27 | `27_inbound_2.py` | `27_inbound_2.json` | `docs/28`（12-20 批入向裁定）|

## §3 審計層

| 腳本 | 職能 | 對應文檔 |
|:--|:--|:--|
| `09_full_audit.py` | 全審計（A–K 組；46 檢查） | 本檔 §4、`01_problem_record §十六` |
| `10_independent_verifier.py` | **L2** 獨立重推（34；不 import L1） | `01_problem_record §十六` |
| `11_doc_crosscheck.py` | **L3** 文檔交叉核（42；唯讀） | `01_problem_record §十六` |
| `run_chain.sh` | driver（動態掃描；audit 殿後） | `README.md`、本檔 §4 |

## §4 執行水位（本輪實測）

```
scripts/*.py = 19（01–18 ＋ 09／10／11 在內）｜run_chain.sh = 1
data/*.json = 18｜data/run_*.log = 18
driver 步數 = 19（動態掃描：L1 15 支 ＋ L2 ＋ L3 ＋ audit 殿後）
```

## §5 路徑衛生

```
scripts/*.py 內 `/tmp/` = 0（`grep -l` 只命中 09_full_audit.py 之『檢查字串』，屬自指白名單，非寫入）
scripts/*.sh 內 `/tmp/` = 0
中間檔一律 $TMPDIR／~/.hermes/cache/scratch
```
