# docs/07 — 腳本清冊（scripts manifest）

**日期**：2026-11-28｜**範圍**：M27 第一輪（`scripts/00–04`）＋ 收尾審計輪（`scripts/05–07`）
**紀律**：每支正典腳本自寫 `data/run_NN_*.log` ＋ `data/NN_*.json`（json 內含 `own_checks`）；`scripts/oneoff/` 本記錄從未有探針，故不存在。

## 一、清冊

| # | 腳本 | 產物 data | 對應文檔 | 自身 checks |
|:-:|:--|:--|:--|:--|
| 00 | `scripts/00_repro_gate.py` | `data/00_repro_gate.json`、`data/run_00_repro_gate.log` | `docs/01` §二／§三 | 34 |
| 01 | `scripts/01_class_invariants.py` | `data/01_class_invariants.json`、`data/run_01_class_invariants.log` | `docs/02` §一–§四 | 6 |
| 02 | `scripts/02_covariance_no_go.py` | `data/02_covariance_no_go.json`、`data/run_02_covariance_no_go.log` | `docs/03` §一–§五 | 12 |
| 03 | `scripts/03_null_mc.py` | `data/03_null_mc.json`、`data/run_03_null_mc.log` | `docs/04` §一–§四 | 6 |
| 04 | `scripts/04_q2_q4.py` | `data/04_q2_q4.json`、`data/run_04_q2_q4.log` | `docs/05` §一–§三 | 16 |
| 05 | `scripts/05_l2_independent_verify.py` | `data/05_l2_independent_verify.json`、`data/run_05_l2_independent_verify.log` | `docs/08` §四（L2 X1–X10） | 27 |
| 06 | `scripts/06_l3_doc_crosscheck.py` | `data/06_l3_doc_crosscheck.json`、`data/run_06_l3_doc_crosscheck.log` | `docs/08` §五（L3 C/R/H） | 45 |
| 07 | `scripts/07_audit_verify.py` | `data/07_audit_verify.json`、`data/run_07_audit_verify.log` | `docs/08` §六（A1–A10、H1–H6） | 見其 json |
| 08 | `scripts/08_invariant_algebra.py` | `data/08_invariant_algebra.json`、`data/run_08_invariant_algebra.log` | `docs/10` §一–§四 | 17 |
| 09 | `scripts/09_chain_scope.py` | `data/09_chain_scope.json`、`data/run_09_chain_scope.log` | `docs/11` §一–§三 | 15 |
| 10 | `scripts/10_carrier_arithmetic.py` | `data/10_carrier_arithmetic.json`、`data/run_10_carrier_arithmetic.log` | `docs/12` §一–§三（含 U7 範圍反例、U8 兩路互核） | 22 |
| 11 | `scripts/11_selection_nogo.py` | `data/11_selection_nogo.json`、`data/run_11_selection_nogo.log` | `docs/13` §一–§四 | 10 |
| 12 | `scripts/12_handoff_audit.py` | `data/12_handoff_audit.json`、`data/run_12_handoff_audit.log` | `docs/14` §一–§四 | 15 |
| 13 | `scripts/13_inbound_receipts.py` | `data/13_inbound_receipts.json`、`data/run_13_inbound_receipts.log` | `docs/15` §一–§三 | 23 |

## 二、方法要點（每支一段）

```
00  重現閘：946 對、43 Δ 類、γ 譜雙約定（/88 主）、ℤ_44 軌、對和族、奇偶定理
01  R1 結構量清單（L1 16 量＋L2 5 項 fence）＋ R2 逐 mod-3 類核恆定（NA1 判準）
02  協變性 no-go：43 = 2·21+1 雙覆蓋、σ-對切開 14/21、協變三分計數
03  MC null 10⁷（seed 271128）：統計量 A（σ-對切開數）＋ B（max_j F）
04  Q2（單元軌四候選身份）／Q4（3∤43 障礙）
05  L2 獨立重算：Burnside／穩定子／ℤ(ζ₈₈) 精確判等／Laplacian 跡（刻意不同路徑）
06  L3 文檔交叉核：16 條 CLAIMS ↔ L2 鍵、引用解析（本地＋跨記錄）、衛生
07  審計器：A1–A10 ＋ H1–H6（本支係元審計，不自我引用計數）
08  殘留續推：δ 三角波摺疊（N1）、無 ℤ/3 分次（T-A7）、協變類大小封閉式（T-A8）、21 對 7/7/7（R2）
09  回執輪：T-A10 鏈特定性（44／88／90 三鏈對照；90-鏈有 ℤ₃ 且等分協變三分存在但 634 位數）
10  N3 續推：T-A11 載體算術判準（3 階元素 ⟺ 3∣|G|；環類永久排除；A₅→44 之商障礙）
11  N4 攻堅：T-A12 分級扭子定理（44-環分級 0 個；90-鏈 3^1335 個但係 torsor；A₅ Sylow-3 無典範）
12  Handoff 賬目審計（唯讀 register.jsonl；H0–H13＋H11b 共 15 判據）
13  入向回執獨立重算（M21 T-A11 十項／M15 T-A12 三腿；A₅ 由 5 點偶置換自建＋Sylow 共軛走訪，不搬其數字）
```

## 三、缺口誠實聲明

```
① 本記錄無 ckpt／scratch 探針：全鏈推導只經 scripts/00–07，故 scripts/oneoff/ 目錄不存在（非漏歸檔）
② 03 之 10⁷ MC 為唯一浮點使用者（明示）；其餘 script dps=60、整數／有理數
③ 05 之 in-shell 判等用 ℤ(ζ₈₈) Φ₈₈ 餘式（精確），數值篩只作候選生成（tol 1e−6，遠寬於精度）
④ 06／07 對跨記錄（M14／M26）只作唯讀存在性核，不重跑對方腳本、不寫對方檔案
```
