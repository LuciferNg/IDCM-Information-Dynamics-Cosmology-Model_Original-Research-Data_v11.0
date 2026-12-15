# docs/04 — 收口：判詞、殘留、重開條件、禁區

> 2026-12-15 ｜ 全鏈 122 檢查 0 FAIL（L1 74／L2 23／L3 25）｜ md5 兩輪逐位一致

## §一 判詞（生效）

```text
verdict = negative（對「d_eff-by-depth 可供 M_Pl/M₀ 之數量級」）
Q1 🔴 否 — 容量（2.895 dex 上限）／細化（L* = 34.284 ∉ ℤ）／數值（0/2,520）／聯集（9.79 dex）
Q2 🔴 否 — χ 未唯一逼出（{2,43,44,45,88}），cut-rank 非譜函數，且容量與 χ 無關
Q3 🔴 定性 — 缺口 = 容量型（範疇），非標度；M₀ = defect anchor 不變
```

## §二 交付清單

```text
docs/   01_r1_prereg.md（凍結）｜02_r1_results.md｜03_q2_q3_verdict.md｜04_closeout.md（本檔）
scripts/ lib_spectrum.py｜01_inputs.py｜02_ladder_capacity.py｜03_depth_scan.py｜04_finegraining.py
         05_bond_dimension.py｜06_sector_union.py｜07_q3_capacity_forms.py
         08_L3_doc_crosscheck.py｜09_L2_independent.py｜run_chain.sh
data/    01–07（七份 JSON）｜logs/ 01–09（九份 canonical stdout）
final_result.md｜README.md｜01_problem_record.md（append）｜SESSION_START.md（append）
```

## §三 水位與確定性

```text
01:15 ｜02:12 ｜03:5 ｜04:11 ｜05:12 ｜06:10 ｜07:9 ＝ L1 74
09:23（L2；不 import lib_spectrum、raw mpmath dps 80）
08:25（L3；docs↔data↔logs、腳本引用、計數、預註冊完整）
合計 122 檢查 0 FAIL
md5（兩輪全鏈重跑逐位一致）：
  01 ecae6cb3bbc15f472ce3bf2d4fc54f0a ｜02 e0c618d5e12ed2f667ab1c86d63f8ee0
  03 451ef7068d5d5e7c5050b5f9dace3931 ｜04 dfb5dcfd82324f11c9a5a592a9624ede
  05 f8e31e8a70e2408e43f7eb006fa6a5d2 ｜06 df93e44cb0752124a7abb7bd17d79ed8
  07 dc47f30531e2ceb335778b740dd7c701
```

## §四 殘留（雙字母碼；本記錄自足）

| 碼 | 項 | 狀態 | 去向 |
|:--:|:--|:--|:--|
| **AB1** | registry 1e−7 級不一致：`N_O38`(1.8018823340071709e40) vs `μ·N_IDCM`(1.8018821500329860517e40)，dev −1.021e−7 | open | register 發還（M8／M30 域；本 M 不改任何上游檔） |
| **AB2** | 樹深 33 之結構來源本輪未重核（引用 M26 `docs/08`）；若 33 改變，扇區聯集界隨之變 | open | 本記錄標記；不重推 |
| **AB3** | 重開監聽：出現【已註冊】離散結構，其鏈站數 ≥ 6.571718328e10 或樹深 ≥ 85 φ-步 | open（監聽） | register note |

## §五 重開條件（本 M 之，任何一項）

```text
R1 出現已註冊離散結構：N_sites ≥ 6.57e10（則 span 容量可達 T）
R2 出現已註冊樹結構：深度 ≥ 85 φ-步（則 chain×tree 聯集可達 T）
R3 出現【非 span 型】遞歸輸出（例如和式／乘積年輪總量）且零參數、過 dof=0 閘
   （M26 docs/08 §六 已把此類列為未覆蓋；本輪同樣未覆蓋）
R4 registry 修正令 T 改變 >1%（現四法同到 1e−7，無此風險）
```

## §六 禁區（本輪新增四條，不得重推）

```text
Z1 以「加深 MERA／RG 深度」重攻 M₀ 標度 —— 容量已封（全 chain 類、全 b_j 選法）
Z2 以 bond dimension χ 作自由參數凑數（χ 未唯一逼出；且容量與 χ 無關）
Z3 以分數深度補 frac(log₄T) = 0.284055（dof ≠ 0）
Z4 以「10–18／17–18 個數量級」描述缺口（生效值 20.641 dex；舊值屬誤讀）
```

## §七 與上游之關係（只經 register，零寫入上游）

```text
M30   ZK1 之死【獨立重建完成】（六個關鍵數字全復現）；新增容量定理、扇區聯集、樹深門檻；
      重開條件① 維持關閉。
O86   N² 重力階層之缺口 → 本輪給出容量型陳述（需 6.57e10 站 / 85 樹層）⟹ 屬標度容量不足，
      非「未推深」。
M8    μ 未動；AB1 之 1e−7 不一致屬 registry 一致度，交其域處理。

★ 更正（版本閘，write-once）：`O86` 屬 **v10.0** ⟹ v11→v10 推送為硬禁（版本隔離）。
  故本 M **不向 v10 任何 pid 寫入**；「→ O86」實際以 **handoff M30（v11 承接 O86 缺口者）** 執行。
```
