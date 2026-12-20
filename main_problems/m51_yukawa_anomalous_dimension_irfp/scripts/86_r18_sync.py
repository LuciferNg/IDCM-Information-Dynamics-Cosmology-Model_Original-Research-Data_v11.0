#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R18 收尾同步：審計器納入 R18、四件套、總帳、docs/24、docs/30 更正、docs/14 三次更正、README。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "207/207"

# ── 1. 審計器 ────────────────────────────────────────────────
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"15_r16_mass_ratio_curve", "16_r17_ratio_relation"]',
              '"15_r16_mass_ratio_curve", "16_r17_ratio_relation", "17_r18_beta_closure"]')
t = t.replace('chk("B2 水位合計 = 191/191（四件套宣稱值）", (tot_pass, tot_all) == (191, 191),',
              'chk("B2 水位合計 = 207/207（四件套宣稱值）", (tot_pass, tot_all) == (207, 207),')
p.write_text(t)
print("audit updated")

# ── 2. docs/30（R15）更正 ──────────────────────────────────
p = ROOT / "docs" / "30_r15_result.md"
t = p.read_text()
t += """
---

## §七 更正（R18，2026-12-14；append-only，原文不動）—— 錨值【不撤銷】

```text
本檔 §一④ 曾判「錨值 5 在任何符號約定／裝配變體下皆不可達 ⟹ 撤銷」。
R18（scripts/17，16/16）機核：該界限之枚舉固定了 |a| = 1/2、|b| = 2/3 ⟹ 實質只掃【N_f = 1】。

更正：β_y(N_f) = 3 + 2N_f/3 ⟹ β(3) = 5 ＝ 錨值（且 N_f = 3 係唯一正整數解）
     ⟹ 錨值 5 【不撤銷】，並得第一性解釋；「不可達」改述為「單味模型（N_f = 1）下不可達」。

本檔之方法論（值級審計、避免任意度量）仍成立；惟結論層面以 R18 為準。
```
"""
p.write_text(t)
print("docs/30 corrected")

# ── 3. docs/14（R7）三次更正 ──────────────────────────────
p = ROOT / "docs" / "14_r7_f7_poles_result.md"
t = p.read_text()
t += """
---

## §更正三（R18，2026-12-14；append-only）—— F7 收口：β(N_f) = 3 + 2N_f/3，錨值 = β(3)

```text
R18（scripts/17_r18_beta_closure.py，16/16）：
  ① π 之正確值 = +2/3（本檔之 −4∫x(1−x) 漏咗 (ℓ²−Δ) = (ℓ²+Δ) − 2Δ 之因數 2，且符號反）
  ② 外部腿極點【相減】（Γ_ren = Z_ψ^{−1}Z_φ^{−1/2}Γ_bare）；本檔用相加
  ③ 規則 β = 2a₁ 以 λφ⁴（+3）校準 ⟹ β(N_f) = 3 + 2N_f/3
  ④ N_f = 1 ⟹ 11/3；★ N_f = 3 ⟹ 5 ＝ 錨值（唯一正整數解）
  ⑤ β > 0 對所有 N_f ⟹ 非漸近自由（物理自洽）

⟹ 本檔「裝配檢定不通過」之判詞【失效】：錨值對，模型少三味。
   MT1 ✅ 通過；F7 係數 ✅ 已導出（形如 (3 + 2N_f/3)·y³/16π²）。
   殘留：IDCM 之 N_f 由何結構指派（屬 M50／M52 之模型定義）。
```
"""
p.write_text(t)
print("docs/14 corrected (3rd)")

# ── 4. docs/24 殘留 ───────────────────────────────────────
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §十 R18 更新（2026-12-14；append-only）—— F7 線全收口

```text
A1 錨值 5                ⚫（R15 撤銷）→ ✅【第一性解釋】：β(N_f) = 3 + 2N_f/3；N_f = 3 ⟹ 5
A2 F7 絕對歸一化         🔴 → ✅【收口】：β_y = (3 + 2N_f/3)·y³/16π²
C1′ 四圖表＋含腿閘        🔴 → ✅【收口】：腿減、規則 β = 2a₁（λφ⁴ 校準）、三支極點含對稱因子
C3 π 之來歷              🔴 → ✅【收口】：正解 +2/3；R7 之 −2/3 漏 2Δ 因數＋符號反
C2 錨值模型歸屬          ✅ → ✅【已答】：N_f = 3（三味／三色於純量自能圈）
MT1（極點裝配自校）      🟡 → ✅ 通過
新開放 F1：N_f 之結構指派  🔴 IDCM 之 Yukawa 圈內究竟幾味？屬 M50／M52 之模型定義（本記錄只給 N_f 依賴）
A4 κ=0 非物理            🟡（不變：κ 之數值仍取決於 a、b 之絕對值 → 本輪已給極點，惟 a、b 之【絕對歸一化】
                            與 VEV 結構仍屬上游）
```

### 一句

```text
五輪追「差一個 3」，答案係：錨值對，模型差三味；而 R7 嘅兩個符號錯啱啱令 |β| 變成 5/3。
```
"""
p.write_text(t)
print("docs/24 updated")

# ── 5. 總帳 §二十 ──────────────────────────────────────────
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §二十 R18 輪（2026-12-14；append-only）— F7 收口：β(N_f) = 3 + 2N_f/3

```text
scripts/17_r18_beta_closure.py（16/16）

① π 正解 +2/3（R7 之 −2/3：漏 (ℓ²−Δ)=(ℓ²+Δ)−2Δ 之因數 2 ＋ 符號反）
② 外部腿相減；a₁ = a + ½b − c；β = 2a₁（λφ⁴ +3 校準）
③ β(N_f) = 3 + 2N_f/3
④ ★ N_f = 3 ⟹ 5 = 錨值（唯一正整數解）⟹ 錨值得到第一性解釋
⑤ β > 0 全 N_f ⟹ 非漸近自由（自洽）
⟹ MT1 ✅、F7 係數 ✅；R7「不通過」判詞失效（理由：單味＋兩符號錯）
```

### 水位（R18 後）

```text
R1 18＋R2 19＋R3 15＋R5 14＋R6 14＋R7 13＋R8 7＋R9 4＋R10 12＋R12 15＋R13 20＋R14 13＋R15 12＋R16 9＋R17 6＋R18 16 ＝ 207/207
```
"""
p.write_text(t)
print("ledger synced")

# ── 6. final_result 補記十二 ───────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記十二（2026-12-14，R18；append-only）—— F7 收口：錨值 5 = β(N_f = 3)

```text
scripts/17_r18_beta_closure.py（16/16）

β_y(N_f) = (3 + 2N_f/3)·y³/16π²

① C3：π 正解 = +2/3（R7 之 −2/3 = 漏 2Δ 因數 ＋ 符號反）
② C1′：外部腿相減；a₁ = a + ½b − c；β = 2a₁（λφ⁴ = +3 校準固定）
③ A2：絕對歸一化已導出（形如上式）
④ ★★ 錨值 5 = β(3)（N_f = 3 係唯一正整數解）⟹ 錨值【冇錯】，R7 之單味模型少三味
⑤ β > 0 全 N_f ⟹ 非漸近自由（無需外來表即自洽）
⟹ MT1 ✅ 通過；F7 ✅ 收口；R7「裝配檢定不通過」判詞失效
殘留：N_f 之結構指派（屬 M50／M52 之模型定義）
```

### 水位

```text
207/207 PASS（…R16 9、R17 6、R18 16）
```
"""
p.write_text(t)
print("final_result synced")

# ── 7. SESSION_START §二十二 ──────────────────────────────
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §二十二 R18：F7 收口 —— 錨值 5 = β(N_f = 3)（2026-12-14；append-only）

```text
β_y(N_f) = (3 + 2N_f/3)·y³/16π²；β(3) = 5 = 錨值（唯一正整數解）
⟹ 錨值對；R7 之 −5/3 係「腿相加 ＋ π 符號反」兩錯合成（單味應為 +11/3）
⟹ MT1 ✅、F7 ✅、C1′／C3 收口；R15 之「錨值撤銷」更正為「單味下不可達」
殘留 F1：N_f 之結構指派（M50／M52 之模型定義）
產物：scripts/17（16/16）｜docs/35（判據）｜docs/36（結果）
水位：{WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 8. 01_problem_record §二十三 ──────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §二十三 第十四階段（append-only；R18 = F7 收口）

```text
# 日期        輪  主題                              產物                              機核
18 2026-12-14 R18 Yukawa β 第一性重推（含 N_f）       scripts/17｜docs/35,36｜data/17     16/16
```

### 一句

```text
β_y(N_f) = 3 + 2N_f/3；N_f = 3 ⟹ 5 = 錨值（唯一正整數解）。錨值對，R7 之單味模型少三味，
且腿符號與 π 各有一錯（合起來令 |β| = 5/3）。MT1／F7 收口。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── 9. README ─────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 191/191 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6）",
              "機核 207/207 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16）")
t = t.replace("docs/34_r17_result.md        R17 結果：★質量比關係式一條方程（代數版判準）",
              "docs/34_r17_result.md        R17 結果：★質量比關係式一條方程（代數版判準）\n"
              "docs/35_r18_prereg.md        R18 判據（★後驗）\n"
              "docs/36_r18_result.md        R18 結果：★★F7 收口 —— β(N_f) = 3 + 2N_f/3；錨值 5 = β(3)")
t = t.replace("scripts/01..16               十五輪主腳本（R12 吸納、R13 殘留、R14 審計、R15 更正、R16 曲線、R17 關係式）",
              "scripts/01..17               十六輪主腳本（R12 吸納、R13 殘留、R14 審計、R15 更正、R16 曲線、R17 關係式、R18 β 收口）")
p.write_text(t)
print("README synced")
