# M51 R2 結果 — Q1：結構已導出、係數未導出（K1 觸發）；★ 二分定理成立

> 執行：`scripts/02_r2_q1_structure.py`（**19/19 PASS、EXIT=0**）。
> 判準：`docs/03_r2_q1_prereg.md`（跑前凍結）。
> 數據 `data/02_r2_q1_structure.json`｜日誌 `logs/02_r2_q1_structure.txt`。

---

## §一 判詞（三句）

```text
① F7 之【結構部分】已由第一性導出（無抄任何 β/γ 表）：ansatz 完備、上/下差異定位、
   以及 ★★ 二分定理 —— 呢三項完全不依賴係數值。
② F7 之【係數部分】未導出：a、b（同型圈 vs 交叉圈）之歸一比、Yukawa-4 歸一化、
   g₁² 係數之數值，全部需要 1-loop 頂點積分（魚圖三點＋腳自能極點），本輪未做
   ⟹ 依 K1 宣佈 method_status = not_established ⟹ 【數值分支（κ 數值、跑動、穩定性譜）停】。
③ 但二分定理已足以判死「靠固定點生質量層次」呢個機制 —— 見 R3（Q2/Q3）。
```

## §二 ★★ 二分定理（本輪主結果）

```text
設 M_u、M_d 為 1-loop 上/下 Yukawa 反常維度矩陣（β(Y)=Y·M，M Hermitian）。
由 J2（上/下頂點之 SU(3)⊗SU(2) 量子數逐腳相同 ⟹ g₃²、g₂² 項恆等）：
    M_u − M_d = (a−b)(Y_u†Y_u − Y_d†Y_d) + (d₁'−d₁)·g₁²·1 ，  d₁ ≠ d₁'（hypercharge）

固定點 M_u = M_d = 0 ⟹ (a−b)(Y_u†Y_u − Y_d†Y_d) = (d₁−d₁')g₁²·1

   支一  a ≠ b ⟹ Y_u†Y_u − Y_d†Y_d = κ·1，κ = (d₁−d₁')g₁²/(a−b) ≠ 0
   支二  a = b ⟹ 0 = (d₁−d₁')g₁² ⟹ 矛盾 ⟹ 【無固定點】

⟹ ★ 任一情形下：1-loop Yukawa 固定點都【唔可能】與「上/下譜獨立」並存。
  支一之形式：{m_{u_i}²} = {m_{d_j}²} + κv²/2（整組平移，配對自由）
⟹ 固定點若被實現，上/下型夸克譜必須近簡併 —— 呢個係【單一 Δ】之斷言，
  唔需要 κ 之數值（K1 阻塞不影響此判）。
```

**雙序不敏感（J4）**：左作用 `(Y_uY_u† − Y_dY_d†)` 與右作用 `(Y_u†Y_u − Y_d†Y_d)` 之特徵多項式逐係數相等（J4.a 機核，一般 3×3）⟹ 定理唔需要先解決 M50 陷阱④（轉置作用次序）之同類風險。

## §三 機核表

| check | 內容 | 機核 |
|:--|:--|:--|
| J1.a–d | 四異常係數（U(1)³、U(1)·grav²、U(1)·SU(2)²、U(1)·SU(3)²） | **0, 0, 0, 0**（Fraction 精確） |
| J2.a–b | C₂(3)=C₂(3̄)=4/3、C₂(2)=3/4、C₂(1)=0 | 由 (N²−1)/(2N) 直接 | 
| J2.c–d | 上/下頂點 SU(3)、SU(2) Casimir 逐腳相同；僅 Y 異 | `Y(Q)=1/6` 共同；`2/3` vs `−1/3` |
| J3.a | 兩 Yukawa 插入之 6 類枚舉（外腳B 只兩種型＋三閉合圈＋規範） | 完備 |
| J3.b | `{Y_u², Y_d², 1}` 世代空間線性獨立 | rank **3** |
| J4.a | char poly(MMᵀ) ≡ char poly(MᵀM) | 差 = 0（一般實 3×3） |
| J4.b | `Y_u²−Y_d²=κ1` ⟹ 譜整組平移 | `{9,25,64}` vs `{9−κ,25−κ,64−κ}` |
| J5.a–d | 二分定理兩支 | 機核（sympy 符號） |
| J6.a–b | 係數帳：4 項 derived、4 項 not-derived | 依 K1，數值分支停 |
| J7 | 兩極限（純 Yukawa 5y³、QED-like）自校 | **未執行**（誠實記錄，非佔位） |

## §四 係數帳（逐項）

```text
derived:group      ① SU(3)、SU(2) 項於 M_u、M_d 恆等
                   ② 只有 g₁² 項可令 M_u ≠ M_d
derived:structure  ③ ansatz 基底 {Y_u², Y_d², 1}（1-loop 兩插入，外腳 Yukawa 型枚舉）
                   ④ trace 項係數 u↔d 對稱（T 於 u↔d 交換不變）
derived:algebra    ⑤ 譜形式：差 = κ·1 ⟺ 整組平移
not-derived        ⑥ a、b 之相對符號與比值（3/2、−3/2）—— 需 SU(2) ε 收縮＋極點抽取
                   ⑦ Yukawa-4 歸一化（純 Yukawa y³ 係數 5）—— 需魚圖三點積分
                   ⑧ g₁² 係數之數值（17/20 與 1/4）—— 需規範頂點＋腳自能
                   ⑨ κ 之數值 —— 依 ⑥⑧
```

## §五 K1 之裁定與其範圍

```text
K1 原文：1-loop 係數若無法以【已知極限】自校 ⟹ 方法未立 ⟹ 停（禁以抄嚟之表充自校）
本輪：兩極限（純 Yukawa、QED-like）皆未執行 ⟹ method_status = not_established
⟹ 停【數值分支】：不作 κ 數值、不作跑動積分、不作固定點穩定性譜
⟹ 不停【結構分支】：二分定理（J5）不依賴任何係數值，其判詞有效
```

**★ 唔降級聲明**：本輪冇用任何現成 β/γ 表（Z1 遵守）；「停」係依預註冊凍結之 K1 執行，
唔係放寬；亦冇用「數值相同」冒充「已導出」。

## §六 更正（append-only，1 條）

```text
① run1（19 checks）J5.c FAIL：`contradiction == -rhs` 用 sympy 結構相等比較
   （`g1sq*(d1p−d1)` vs `−(d1−d1p)*g1sq`）⟹ 檢查式錯，非數據錯。
   改為 `simplify(contradiction + rhs) == 0`。原始產物凍結：
   logs/02_r2_q1_structure.run1_FROZEN.txt｜data/02_r2_q1_structure.run1_FROZEN.json（18/19）
```

## §七 邊界

```text
① 二分定理用「M 之基底 = {Y_u², Y_d², 1}」；若 2-loop 或高維算子引入新結構則不適用（本 M 只到 1-loop）。
② 二分定理假設 M_u、M_d 中之 trace 項係數相同（由 T 之 u↔d 對稱）—— 若 u、d 之內容不同則不成立（SM 內容下成立，J1/J3）。
③ 「配對自由」係指譜為多重集（質量本徵態兩側無關聯）；未計 CKM 混合之影響。
```
