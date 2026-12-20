#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R31 收尾同步（含 docs/48 §更正、docs/24、四件套）。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "288/288"

p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"26_r28_one_loop_recheck", "27_r30_correction_audit"]',
              '"26_r28_one_loop_recheck", "27_r30_correction_audit", "28_r31_laurent_correction"]')
t = t.replace('chk("B2 水位合計 = 283/283（四件套宣稱值）", (tot_pass, tot_all) == (283, 283),',
              'chk("B2 水位合計 = 288/288（四件套宣稱值）", (tot_pass, tot_all) == (288, 288),')
t = t.replace('not p.startswith(("72_", "73_",', 'not p.startswith(("70_", "71_", "72_", "73_",')
p.write_text(t)
print("audit updated")

# docs/48 §更正（Laurent 表）
p = ROOT / "docs" / "48_r24_result.md"
t = p.read_text()
t += """
---

## §更正二（R31，2026-12-19；append-only）—— I(1,2,1) 之常數

```text
原文（本檔 §三）：I(1,2,1) 常數 = −9/2 − 5π²/24 − 11γ_E²/4 + 15γ_E/2（= −3.1432893873）
更正（M53 外送核數首先指出，本 O R31 獨立驗證通過；scripts/28，5/5）：
   正確 = −9/2 − γ_E² + π²/12 + 3γ_E（= −2.2790638957）
   驗證：mpmath 50 dps LSQ 兩組窗口 ⟹ −2.28634／−2.28087（Δ(M53) = 0.0073 vs Δ(舊) = 0.857）
   1/ε² = −1/2、1/ε = −3/2 + γ_E 兩階【不變】✓
根因：Γ 展開階不足 —— 雙極點需 ≥ 3 階，本檔用 order=2（新禁則 M5）
封閉式本身不受影響（R26 之數值核係核封閉式，非 Laurent 抽取）
```
"""
p.write_text(t)
print("docs/48 correction appended")

p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §二十三 R31 更新（2026-12-19；append-only）—— 三條入向處置 ＋ 新禁則 M5

```text
入向三條（M52 22:06｜M53 22:13｜M53 22:21）全部處置，待承接清零。

① M52：我 R28 對其影響 = 零（機核）；並答 (N, n_s) 之一半 ——
   每代每 sector 恰 1 Dirac；★5-plet 為實 5 維 ⟹ n_s = 5 ⟹ 夸克式讀法 N ∈ {1,3,9,18}
   ⟹ N·n_s ≥ 5 ⟹ β₁ ≥ 11 ⟹ 錨值 5 在夸克內容下【不可達】
   環不固定者：色是否 factor out（N = 3/9）、sector 數、5-plet 重數 ⟹ 屬 M50
② M53：XC3 對象 = (b) 動力學固定點軌跡側（非 T3c 代數射線）⟹ 我方 (a) 讀法銷案
   R28 對其影響 = 零（T-M53-Y：形狀流只依賴 Y³ 支，b 項恆消）
③ ★M53 外送核數抓到本 O 一格真錯：I(1,2,1) 常數（見 docs/48 §更正二）

★ 新禁則 M5：Laurent 展開階須隨極點階數遞增（抽 ε^{−n} 之常數需 ≥ n+1 階；
   雙極點 order ≥ 3）。M1–M5 五禁則。
```

### 殘留現況（R31 後）

```text
A6  🟡  情境：n_s = 5 已定（M52）；N 待 M50（3 抑或 9）⟹ β₁ ≥ 11；β^(2) 之 C_{2,1} 未算
B2  🟡  上游
R19 🟡  已撤回
其餘 ✅｜禁則 M1–M5
```
"""
p.write_text(t)
print("docs/24 updated")

p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §三十一 R31 輪（2026-12-19；append-only）— 三條入向回執

```text
scripts/28_r31_laurent_correction.py（5/5；run1–run3 凍結）

M53 外送核數：三格三階全中，I(1,2,1) 常數錯 ⟹ 我方獨立驗證接受（Δ 0.0073 vs 0.857）
根因：Γ 展開階不足（雙極點需 ≥3 階）⟹ 新禁則 M5
M52 之答：n_s = 5（5-plet 為實 5 維）⟹ 夸克式 N·n_s ≥ 5 ⟹ β₁ ≥ 11 ⟹ 錨值 5 不可達
M53 之答：XC3 = (b) 動力學側；R28 對其影響零
```

### 水位（R31 後）

```text
…R30 4＋R31 5 ＝ 288/288
```
"""
p.write_text(t)
print("ledger synced")

p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記二十三（2026-12-19，R31；append-only）—— 三條入向：M53 抓到真錯

```text
scripts/28_r31_laurent_correction.py（5/5）

① M53 外送核數（其 R22 5/5）指出我 R24 之 I(1,2,1) 常數錯 —— 我方獨立驗證接受：
   正確 = −9/2 − γ² + π²/12 + 3γ（−2.27906）；舊值 −3.14329 錯（Δ 0.857）
   根因：Γ 展開階不足（雙極點需 ≥3 階）⟹ 新禁則 M5
   封閉式不受影響（R26 核係核封閉式）
② M52 答 (N, n_s) 之一半：每代每 sector 恰 1 Dirac；★5-plet 為實 5 維 ⟹ n_s = 5
   ⟹ 夸克式讀法 N ∈ {{1,3,9,18}} ⟹ N·n_s ≥ 5 ⟹ β₁ ≥ 11 ⟹ 【錨值 5 在夸克內容下不可達】
③ M53 答 XC3 對象 = (b) 動力學固定點軌跡側 ⟹ 我方 (a) 讀法銷案；R28 對其影響零
```

### 水位

```text
288/288 PASS
```
"""
p.write_text(t)
print("final_result synced")

p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §三十五 R31：三條入向回執（2026-12-19；append-only）

```text
M53 抓到真錯：I(1,2,1) 常數 ⟹ 更正（−9/2 − γ² + π²/12 + 3γ）；根因 Γ 展開階；新禁則 M5
M52：n_s = 5（5-plet 實 5 維）⟹ 夸克 β₁ ≥ 11 ⟹ 錨值 5 不可達
M53：XC3 = (b) 動力學側；R28 影響零
產物：scripts/28（5/5）｜docs/59｜docs/60｜docs/48 §更正二｜水位 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §三十六 第二十七階段（append-only；R31 = 入向回執處理）

```text
# 日期        輪  主題                        產物                              機核
31 2026-12-19 R31 三條入向（M52×1、M53×2）     scripts/28｜docs/59,60｜data/28    5/5
```

### 一句

```text
外部核數抓到我一個真錯（雙極點只展開兩階）；而 M52 之答更重：n_s = 5 ⟹ 錨值 5 唔可能係夸克。
水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 283/283 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7、R27 10、R28 7、R30 4）",
              "機核 288/288 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7、R27 10、R28 7、R30 4、R31 5）")
t = t.replace("docs/58_r30_result.md        R30 結果：更正傳播審計（11 檔全覆蓋、0 未標）",
              "docs/58_r30_result.md        R30 結果：更正傳播審計（11 檔全覆蓋、0 未標）\n"
              "docs/59_r31_prereg.md        R31 判據（★後驗；run1–run3 凍結）\n"
              "docs/60_r31_result.md        R31 結果：三條入向；M53 抓到真錯（I(1,2,1) 常數）")
t = t.replace("scripts/01..27               二十六輪主腳本（…R28 1-loop 重算、R30 傳播審計）",
              "scripts/01..28               二十七輪主腳本（…R30 傳播審計、R31 Laurent 更正）")
t = t.replace("★ 更正一覽（R28）：b = 2N·n_s（非 2/3）｜c = 0（非 −1）｜β_1 = N + 2N·n_s｜錨值 5 ⟺ N·n_s = 2｜R19 撤回",
              "★ 更正一覽：R28 — b = 2N·n_s（非 2/3）｜c = 0（非 −1）｜β_1 = N + 2N·n_s｜錨值 5 ⟺ N·n_s = 2｜R19 撤回\n"
              "★ 更正一覽：R31 — I(1,2,1) 常數 = −9/2 − γ² + π²/12 + 3γ（舊值錯）；禁則 M5\n"
              "★ 情境：n_s = 5（M52：5-plet 為實 5 維）⟹ 夸克式 N·n_s ≥ 5 ⟹ β₁ ≥ 11（N 待 M50）")
p.write_text(t)
print("README synced")
