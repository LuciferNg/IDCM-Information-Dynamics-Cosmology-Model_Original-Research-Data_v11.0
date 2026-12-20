#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R15 收尾同步：審計器納入 R15、四件套、總帳、docs/14 二次更正、docs/28 自我撤回、docs/24。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "176/176"

# ── 1. 審計器 ────────────────────────────────────────────────
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"12_r13_residuals", "13_r14_assembly"]', '"12_r13_residuals", "13_r14_assembly", "14_r15_pi_audit"]')
t = t.replace('chk("B2 水位合計 = 164/164（四件套宣稱值）", (tot_pass, tot_all) == (164, 164),',
              'chk("B2 水位合計 = 176/176（四件套宣稱值）", (tot_pass, tot_all) == (176, 176),')
t = t.replace('not p.startswith(("90_", "91_",', 'not p.startswith(("89_", "90_", "91_",')
p.write_text(t)
print("audit updated")

# ── 2. docs/28 自我撤回 ─────────────────────────────────────
p = ROOT / "docs" / "28_r14_result.md"
t = p.read_text()
t += """
---

## §更正（R15，2026-12-14；append-only，原文不動）—— 本檔 §一① 之理由【撤回】

```text
本檔原判：R7 之 π「不含 1/2」⟹ 不對稱 ⟹ 檢定無效。
R15（scripts/14_r15_pi_audit.py，12/12）機核：|π_R7| = 2/3 = ½·(4/3) = 對稱化後之正確值
⟹ 「缺 1/2」係【字串級檢查】之誤報（在源碼行搵 '1/2'，搵唔到即判缺）。
   Z3.b 撤回。真缺陷係【符號】（R7 記 −2/3，正確 +2/3），且其推導來歷無法由原始分子重現
   （歐氏數值比 dS/dB = −1/3 ≠ ±4/3）。

存活之部分（理由換、結論留）：
  ①「檢定無效」仍成立 —— 但理由改為：λφ⁴ 閘【無外部腿】⟹ 從未固定腿符號；
    R8 之 Ward 係 QED 型，未及 Yukawa 頂點（機核掃 docs/16：無 Yukawa-Ward 陳述）。
  ② 錨值 5 之撤銷【升級為符號無關】：8 符號指派 × 3 裝配變體 ⟹ 16 個 β 值，max|β| = 11/3 < 5。

方法論教訓：凡「A 有 X、B 冇 X」之指控，必須以【值】比對，不得以源碼字面。
```
"""
p.write_text(t)
print("docs/28 amended")

# ── 3. docs/14 二次更正 ─────────────────────────────────────
p = ROOT / "docs" / "14_r7_f7_poles_result.md"
t = p.read_text()
t += """
---

## §更正二（R15，2026-12-14；append-only）—— 上一節之理由收窄；錨值撤銷改為符號無關

```text
R14 之 §更正（上一節）判「λφ⁴ 有 1/2、π 無 1/2 ⟹ 不對稱」。R15 機核：該指控係字串級誤報。
正確之處置：
  ① π 之大小 2/3 係【正確】（= ½ × 8∫x(1−x) = ½ × 4/3）；本檔所記之【符號】− 有誤（正確 +2/3）。
  ② 本檔之裝配（腿相加）從未被任何閘驗過：λφ⁴ 校準無外部腿，R8 之 Ward 係 QED 型。
  ③ 錨值 5 之不可達性【符號無關】：所有 8 種符號指派 × 3 裝配變體給 |β| ≤ 11/3 < 5（R15 Z5）。

⟹ 本檔「裝配檢定不通過」與「錨值相符」兩種可能皆未證成；唯一確定者：錨值 5 不可達。
```
"""
p.write_text(t)
print("docs/14 amended (2nd)")

# ── 4. docs/24 殘留 ────────────────────────────────────────
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §七 R15 更新（2026-12-14；append-only）

```text
A1 錨值 5              🔴 → ⚫【撤銷，符號無關】：|β| ≤ 11/3 < 5（8 符號 × 3 裝配，16 值）
C1 四圖表重建          🔴 → 🔴 C1′ 細化：需【含腿閘】；閘清單 ①λφ⁴（已過）②abelian Yukawa Ward Z₁=Z_ψ（未做）
C2 錨值模型歸屬        🔴 → ✅ 註銷（錨值已撤銷，無需歸屬）
新開放 C3：π 之推導來歷 🔴 R7 之 −4∫x(1−x) 無法由原始分子重現（歐氏比 −1/3 ≠ ±4/3）；
                        大小雖對，來歷未證 ⟹ 屬 C1′ 之一部
方法論 M1：字串級審計     🔴 禁用：凡「有/無某因子」之判定必須以【值】比對（R14 之教訓）
```
"""
p.write_text(t)
print("docs/24 updated")

# ── 5. 總帳 §十七 ──────────────────────────────────────────
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §十七 R15 輪（2026-12-14；append-only）— R14 之自我更正

```text
scripts/14_r15_pi_audit.py（12/12）

撤回：R14 Z3.b「π 缺 1/2」係字串級誤報（|π| = 2/3 = ½×4/3 ⟹ 大小正確）
真缺陷：π 之【符號】（R7 −2/3 vs 正確 +2/3）＋ 推導來歷不可重現（歐氏 dS/dB = −1/3 ≠ ±4/3）
真缺口：λφ⁴ 閘無外部腿 ⟹ 腿符號無閘（R8 Ward 係 QED 型）
★ 最強：8 符號 × 3 裝配 = 16 個 β，max|β| = 11/3 < 5 ⟹ 錨值 5 撤銷【符號無關】
```

### 水位（R15 後）

```text
R1 18＋R2 19＋R3 15＋R5 14＋R6 14＋R7 13＋R8 7＋R9 4＋R10 12＋R12 15＋R13 20＋R14 13＋R15 12 ＝ 176/176
```
"""
p.write_text(t)
print("ledger synced")

# ── 6. final_result 補記九 ─────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記九（2026-12-14，R15；append-only）—— R14 之自我更正

```text
撤回：R14 之「R7 之 π 缺 1/2」係【字串級】誤報 —— |π| = 2/3 = ½×(4/3) 已含對稱因子
真缺陷：π 之符號（R7 −2/3，正確 +2/3）；且其推導來歷不可由原始分子重現（歐氏比 −1/3 ≠ ±4/3）
真缺口：λφ⁴ 閘【無外部腿】⟹ 裝配之腿符號從未被任何閘測過（R8 Ward 係 QED 型）
★ 錨值 5 撤銷【符號無關】：8 種符號指派 × 3 裝配變體 ⟹ max|β| = 11/3 < 5

C1′ 細化：重算 β 前必須以【含腿閘】固定腿符號（建議 abelian Yukawa Ward Z₁ = Z_ψ，不涉 β 表）
方法論：凡「有／無某因子」之判定，必須以【值】比對（本記錄第二次同類錯，已入 docs/24 §七）
```

### 水位

```text
176/176 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12）
```
"""
p.write_text(t)
print("final_result synced")

# ── 7. SESSION_START §十九 ────────────────────────────────
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §十九 R15：R14 之自我更正（2026-12-14；append-only）

```text
R14 判「R7 之 π 缺 1/2」⟹ 【撤回】（字串級誤報：|π| = 2/3 = ½×4/3 已含對稱因子）
真缺陷：π 之符號；真缺口：λφ⁴ 閘無外部腿 ⟹ 腿符號無閘
★ 錨值 5 撤銷【符號無關】：max|β| = 11/3 < 5（16 個裝配／符號組合）
下一步（若續）：abelian Yukawa Ward Z₁ = Z_ψ 作含腿閘 ⟹ 方能定 β
水位：{WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 8. 01_problem_record §二十 ────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §二十 第十一階段（append-only；R15 = R14 之自我更正）

```text
# 日期        輪  主題                          產物                              機核
15 2026-12-14 R15 R14 誤報之撤回＋錨值符號無關判定 scripts/14｜docs/29,30｜data/14   12/12
```

### 一句

```text
R14 之「π 缺 1/2」係字串級誤報（|π| 已含 ½）；真缺陷係 π 之符號、真缺口係腿符號無閘。
錨值 5 之撤銷升級為符號無關：max|β| = 11/3 < 5。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── 9. README ─────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 164/164 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13）",
              "機核 176/176 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12）")
t = t.replace("docs/28_r14_result.md        R14 結果：R7 裝配檢定判【無效】（對稱因子不對稱）",
              "docs/28_r14_result.md        R14 結果：R7 裝配檢定判【無效】（§更正：理由已由 R15 收窄）\n"
              "docs/29_r15_prereg.md        R15 判據（★後驗；值級審計取代字串級）\n"
              "docs/30_r15_result.md        R15 結果：R14 誤報撤回；錨值 5 撤銷【符號無關】")
t = t.replace("scripts/01..13               十二輪主腳本（含 R12 吸納、R13 殘留、R14 裝配審計）",
              "scripts/01..14               十三輪主腳本（含 R12 吸納、R13 殘留、R14 裝配審計、R15 更正）")
p.write_text(t)
print("README synced")
