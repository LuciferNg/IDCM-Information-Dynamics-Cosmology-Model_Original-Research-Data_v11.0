#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R7 收尾：總帳／final_result／逐輪索引／SESSION_START／README 更新（append-only）。"""
from pathlib import Path

D = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")

# ── docs/07 總帳 ──────────────────────────────────────────────
p = D / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §九 R7 增補（2026-12-13；append-only）

### R7  MT1（F7）：三支極點算出，但裝配檢定**不通過**（13/13；N8 係斷言失敗之 check）

```text
極點抽取器已建：master integrals I₁/I₂/I₃ 之 ε-級數（Γ 函數精確）
   ＋ mpmath 硬截斷數值獨立驗（ln Λ 係數相對誤差 4.3e-12）
三支極點（明示約定見 docs/14 §四）：σ = 1/2｜π = −2/3｜F = −1
λφ⁴ 校準通過：三通道 × 1/2 ⟹ 全極點 3/2·λ̂ ⟹ 規則 β = 2×(極點) ⟹ 3λ²/16π² ✓
★ 同一規則套 Yukawa：全極點 −5/6 ⟹ β_naive = −5/3 ≠ 錨值 5 ⟹ 不通過
   診斷（記錄用）：|β_naive| / 錨 = 1/3 ⟹ 差恰為因數 3 —— 線索，非推導；乘 3 = 湊數（禁）
⟹ K1 未通過 ⟹ MT1 未閉合；σ、π、F 不得作 β 係數引用
⟹ 下一步（可分辨）：同引擎算 QED β_e（Ward Z₁=Z₂）或複純量版本之獨立校準
```

### 量帳增補（R7）

```text
量                        值／結論                                  成本   狀態
────────────────────────────────────────────────────────────────────────────
極點抽取器                 可重用（ε-級數＋數值獨立驗）                0      ✅
σ（費米自能）              1/2（明示約定）                            0      🟡 中間量
π（純量自能）              −2/3                                       0      🟡 中間量
F（魚圖）                  −1                                         0      🟡 中間量
λφ⁴ 裝配規則               β = 2×(全頂點極點)；3λ²/16π² ✓             0      ✅
Yukawa 裝配                −5/3 vs 錨 5 ⟹ 🔴 不通過                    —      🔴
────────────────────────────────────────────────────────────────────────────
```

### 水位（累計）

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＝ 93/93 PASS（0 FAIL；5 支舊 run 已凍結）
```
"""
p.write_text(t)
print("docs/07 ok")

# ── final_result 補記（第二次）────────────────────────────────
p = D / "final_result.md"
t = p.read_text()
t += """
---

## ★ 補記二（2026-12-13，append-only；上文全部保留）—— R7：F7 之極點已算、裝配未過

```text
三支極點（純 Yukawa，明示約定 docs/14 §四）：σ = 1/2｜π = −2/3｜F = −1
λφ⁴ 校準：β = 2×(全頂點極點) 可復現 3λ²/16π² ✓
Yukawa 裝配：−5/3 vs 錨 5 ⟹ ★ 不通過（差異恰為因數 3；線索，非推導）
⟹ K1 未通過：σ、π、F 不得寫成 β 係數；MT1 維持未閉合
⟹ 判詞（negative）不變 —— R2/R3/R5 皆不依賴此三數
```

### 殘餘最終狀態

| 碼 | 狀態 | 說明 |
|:-:|:--|:--|
| `MT1` | 🟡 未閉合（再收窄） | 三支極點已算；剩「裝配／錨之自校」⟹ 需獨立鏈（QED `β_e` 或複純量版本） |
| `MT2` | 凍結 | 2-loop 未做（K2 精神）；且 MT1 未閉合前無意義 |
| `MT3` | ✅ 關閉 | T-M51c 兩難定理 |
| `MT4` | 不變 | A₅ 條件性 |

### 水位

```text
scripts 01..06 ＝ 18+19+15+14+14+13 ＝ 93/93 PASS
凍結之舊 run：5 支（全部 FAIL 皆屬檢查式／預註冊算術錯，非理論結果）
```
"""
p.write_text(t)
print("final_result ok")

# ── 01_problem_record §十二 ──────────────────────────────────
p = D / "01_problem_record.md"
t = p.read_text()
t += """
---

## §十二 第三階段時序（append-only；R7）

```text
# 日期        輪  主題                                   產物                                   機核
7 2026-12-13  R7  MT1：三支極點（σ/π/F）＋裝配檢定         docs/13,14｜data/06｜logs/06            13/13
```

### 一句

```text
極點抽取器建立（ε-級數 ＋ mpmath 數值獨立驗，相對誤差 4.3e-12）；σ=1/2、π=−2/3、F=−1；
λφ⁴ 校準通過（β=2×極點 ⟹ 3λ²/16π²）；但 Yukawa 裝配 −5/3 ≠ 錨 5 ⟹ 不通過 ⟹ K1 確認。
★ σ、π、F 不得作 β 係數引用（明示約定見 docs/14 §四）。MT1 未閉合。
```

### 更正（本節自身）

```text
① 預註冊 N7 之手導值 −1/3 錯（重複計 2×(1/2)σ）；機核給 −5/6。run1 產物已凍結，預註冊值作廢。
② 未引入任何擬合因數（預註冊 X1 遵守）；未宣稱 F7 完成。
```
"""
p.write_text(t)
print("01_problem_record ok")

# ── SESSION_START §十 ───────────────────────────────────────
p = D / "SESSION_START.md"
t = p.read_text()
t += """
---

## §十 第三階段 Session 記錄（2026-12-13；append-only）

```text
R7（13/13）：三支極點積分按明示約定算出 —— σ = 1/2、π = −2/3、F = −1；
極點抽取器用 Γ 函數 ε-級數，並以 mpmath 硬截斷數值獨立驗（相對誤差 4.3e-12）；
λφ⁴ 校準復現 3λ²/16π²（規則 β = 2×全頂點極點）；
★ 但 Yukawa 裝配 = −5/3 ≠ 錨 5 ⟹ 檢定不通過（差異恰為因數 3，屬線索非推導）。

判：K1 未通過 ⟹ F7 未完成、MT1 未閉合；σ、π、F 只可作中間量（約定見 docs/14 §四）。
   本輪【未】引入任何擬合因數，亦未宣稱 F7 完成。

下一步（可分辨，下一輪）：
  ① 同引擎算 QED β_e（Ward 恆等式 Z₁ = Z₂）—— 頂點/自能結構最簡，最能定裝配
  ② 或算複純量（Higgs-Yukawa）版本，比較兩錨之差是否正好因子 2
  ③ 上述之一通過，才有資格回頭判 Yukawa 三支積分誰錯
```
"""
p.write_text(t)
print("SESSION_START ok")

# ── README ──────────────────────────────────────────────────
p = D / "README.md"
t = p.read_text()
t = t.replace("機核 80/80 PASS（R1 18、R2 19、R3 15、R5 14、R6 14）",
              "機核 93/93 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13）")
t = t.replace("scripts 5（＋收尾 2）｜docs 12｜data 5（＋3 frozen）｜logs 5（＋3 frozen）",
              "scripts 6（＋收尾 2）｜docs 14｜data 6（＋5 frozen）｜logs 6（＋5 frozen）")
t = t.replace("F7 殘留：絕對歸一化未導出（K1 觸發，非否證）—— 已收窄，見 final_result.md 殘餘 MT1",
              "F7 殘留：三支極點已算（σ/π/F），但裝配檢定不通過 ⟹ K1 確認，不得引用係數（docs/14）")
t = t.replace("docs/11_r6_mt1_prereg.md     docs/12_r6_mt1_result.md     MT1 收窄：hypercharge 17:5（14/14）",
              "docs/11_r6_mt1_prereg.md     docs/12_r6_mt1_result.md     MT1 收窄：hypercharge 17:5（14/14）\n"
              "docs/13_r7_f7_prereg.md      docs/14_r7_f7_poles_result.md MT1：三支極點 σ/π/F＋裝配檢定不通過（13/13）")
t = t.replace("scripts/01..05               五輪主腳本｜97/98/99 收尾與自檢工具",
              "scripts/01..06               六輪主腳本｜97/98/99 收尾與自檢工具")
t = t.replace("data/01..05 ＋ *.run{1,2}_FROZEN.*（FAIL 原始產物，未改寫）",
              "data/01..06 ＋ *.run{1}_FROZEN.*（FAIL 原始產物，未改寫）")
t = t.replace("logs/01..05 ＋ *.run{1,2}_FROZEN.*",
              "logs/01..06 ＋ *.run{1}_FROZEN.*")
t = t.replace(
"""MT1  F7 絕對歸一化（a、b 含符號、c、Yukawa-4 之 5）—— 🟡 已收窄為「單一有理 λ ＋ 三支極點積分」；
     κ ∝ g₁² 已精確、hypercharge 比 17:5 已導出；工作單見 docs/12 §四""",
"""MT1  F7 絕對歸一化 —— 🟡 未閉合。R6：κ ∝ g₁² 精確、hypercharge 比 17:5 已導出；
     R7：三支極點算出（σ=1/2、π=−2/3、F=−1），但裝配檢定不通過（−5/3 vs 錨 5）
     ⟹ 不得引用係數；下一步 = QED β_e 或複純量版本之獨立校準（docs/14 §五）""")
p.write_text(t)
print("README ok")
