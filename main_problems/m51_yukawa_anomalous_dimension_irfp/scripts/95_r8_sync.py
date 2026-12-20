#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R8 收尾：總帳／final_result／逐輪索引／SESSION_START／README（append-only）。"""
from pathlib import Path

D = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")

p = D / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §十 R8 增補（2026-12-13；append-only）

### R8  MT1：機器由 Ward 恆等式驗證（7/7）

```text
QED 1-loop：a = (D−2)/2、λ = (D−2)²/D ⟹ 於 D = 4 皆 = 1 ⟹ ★ Z₁ = Z₂（Ward）逐位成立
  λ − a = ε(1−ε)/(ε−2) = O(ε) ⟹ 極點層無破壞
⟹ 費曼參數化／極點抽取／γ 代數【立】（零表輸入：Ward 係對稱性恆等式）
權重掃描 25 組（F = −1 固定）零命中 ⟹ 故障唔可能只係權重；自然權重下需 F = 7/3 vs 實算 −1
⟹ 故障收窄至【魚圖 F】＋【三線性耦合裝配權重】；MT1 仍未閉合
```

### 量帳增補（R8）

```text
量                          值／結論                                成本   狀態
──────────────────────────────────────────────────────────────────────────
QED a（Σ 極點）              (D−2)/2 → 1                            0      ✅（機器驗）
QED λ（Λ 極點）              (D−2)²/D → 1                           0      ✅（機器驗）
Ward Z₁ = Z₂                 D = 4 逐位成立                          0      ✅
權重掃描（定位）             25 組 0 命中；需 F = 7/3               0      🔴 定位
──────────────────────────────────────────────────────────────────────────
```

### 水位

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＋ R8 7 ＝ 100/100 PASS
```
"""
p.write_text(t)
print("docs/07")

p = D / "final_result.md"
t = p.read_text()
t += """
---

## ★ 補記三（2026-12-13，append-only）—— R8：機器已驗，故障收窄至魚圖

```text
Ward 恆等式（Z₁ = Z₂）：a = (D−2)/2、λ = (D−2)²/D，於 D = 4 皆 = 1 ⟹ 逐位成立
⟹ 費曼參數／極點抽取／γ 代數 = 立（零表輸入，屬對稱性恆等式）
權重掃描 25 組零命中 ⟹ 故障唔可能只係權重；自然權重下需 F = 7/3，實算 −1 ⟹ 魚圖最可疑
⟹ MT1 仍未閉合；σ、π、F 仍不得作 β 係數引用
⟹ R9 工作單：魚圖與純量自能之【獨立數值硬截斷驗】，再用 m = y⟨φ⟩ 之 γ_m 恆等式驗裝配
```

| 碼 | 最終狀態 | 說明 |
|:-:|:--|:--|
| `MT1` | 🟡 未閉合（已定位） | 機器立；故障在魚圖 F 與三線性裝配權重；R9 工作單見 docs/16 §四 |
| `MT2` | 凍結 | 2-loop 未做 |
| `MT3` | ✅ 關閉 | T-M51c |
| `MT4` | 不變 | A₅ 條件性 |

水位：`01..07` = 18+19+15+14+14+13+7 = **100/100 PASS**
"""
p.write_text(t)
print("final_result")

p = D / "01_problem_record.md"
t = p.read_text()
t += """
---

## §十三 第四階段時序（append-only；R8）

```text
# 日期        輪  主題                                   產物                                   機核
8 2026-12-13  R8  QED Ward 檢定（機器自校）＋故障定位      docs/15,16｜data/07｜logs/07            7/7
```

### 一句

```text
a = (D−2)/2、λ = (D−2)²/D ⟹ D=4 皆 1 ⟹ Z₁ = Z₂（Ward，恆等式，零表輸入）⟹ 機器立。
權重掃描 25 組零命中 ⟹ 故障唔只係權重；自然權重需 F = 7/3 vs 實算 −1 ⟹ 魚圖最可疑。
MT1 仍未閉合；σ、π、F 不得作 β 係數引用。R9 工作單 = 兩支獨立數值驗 ＋ γ_m 恆等式驗裝配。
```
"""
p.write_text(t)
print("01_problem_record")

p = D / "SESSION_START.md"
t = p.read_text()
t += """
---

## §十一 第四階段 Session 記錄（2026-12-13；append-only）

```text
R8（7/7）：用 QED Ward 恆等式檢定機器 —— 唔靠任何表。
  Σ 極點 a = (D−2)/2 = 1−ε；Λ^μ 極點 λ = (D−2)²/D ⟹ 於 D = 4 兩者皆 1 ⟹ Z₁ = Z₂ ✓
  ⟹ 費曼參數化、極點抽取、γ 代數皆立（R7 之 σ、π、F 計算式可信）
  權重掃描 25 組零命中 ⟹ 故障唔可能只係裝配權重；自然權重下需 F = 7/3，實算 −1 ⟹ 魚圖最可疑

狀態：MT1 仍未閉合（σ、π、F 不得作 β 係數）；M51 判詞（negative）不變。

R9 工作單（未做，見 docs/16 §四）：
  ① 魚圖獨立數值驗（歐氏硬截斷，Dirac-identity 投影為純量 (k+a)·(k+b)，取 ln Λ 係數）
  ② 純量自能獨立數值驗（驗 π = −2/3 之符號）
  ③ 若 ①② 吻合 ⟹ 故障在裝配（三線性耦合 Z_ψZ_φ^{1/2} 權重）或錨值定義
  ④ 裝配檢定改用恆等式：m = y⟨φ⟩ ⟹ γ_m = −(β_y/y + (1/2)γ_φ) 之自洽性
```
"""
p.write_text(t)
print("SESSION_START")

p = D / "README.md"
t = p.read_text()
t = t.replace("機核 93/93 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13）",
              "機核 100/100 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7）")
t = t.replace("scripts 6（＋收尾 2）｜docs 14", "scripts 7（＋收尾 3）｜docs 16")
t = t.replace("F7 殘留：三支極點已算（σ/π/F），但裝配檢定不通過 ⟹ K1 確認，不得引用係數（docs/14）",
              "F7 殘留：三支極點已算；機器已由 Ward 恆等式驗證；裝配仍未過，故障定位至魚圖 F（docs/14、16）")
t = t.replace("docs/13_r7_f7_prereg.md      docs/14_r7_f7_poles_result.md MT1：三支極點 σ/π/F＋裝配檢定不通過（13/13）",
              "docs/13_r7_f7_prereg.md      docs/14_r7_f7_poles_result.md MT1：三支極點 σ/π/F＋裝配檢定不通過（13/13）\n"
              "docs/15_r8_ward_prereg.md    docs/16_r8_ward_result.md    QED Ward 自校＋故障定位至魚圖（7/7）")
t = t.replace("scripts/01..06               六輪主腳本", "scripts/01..07               七輪主腳本")
t = t.replace("data/01..06 ＋ *.run{1}_FROZEN.*", "data/01..07 ＋ *.run{1}_FROZEN.*")
t = t.replace("logs/01..06 ＋ *.run{1}_FROZEN.*", "logs/01..07 ＋ *.run{1}_FROZEN.*")
t = t.replace(
"""MT1  F7 絕對歸一化 —— 🟡 未閉合。R6：κ ∝ g₁² 精確、hypercharge 比 17:5 已導出；
     R7：三支極點算出（σ=1/2、π=−2/3、F=−1），但裝配檢定不通過（−5/3 vs 錨 5）
     ⟹ 不得引用係數；下一步 = QED β_e 或複純量版本之獨立校準（docs/14 §五）""",
"""MT1  F7 絕對歸一化 —— 🟡 未閉合（已定位）。R6：κ ∝ g₁² 精確、hypercharge 17:5 已導出；
     R7：三支極點 σ=1/2、π=−2/3、F=−1；裝配 −5/3 ≠ 錨 5 ⟹ 不通過；
     R8：Ward（Z₁=Z₂）驗證機器 ⟹ 故障收窄至魚圖 F（需 7/3 vs 實 −1）＋三線性裝配權重
     ⟹ 不得引用係數；R9 工作單見 docs/16 §四""")
p.write_text(t)
print("README")
