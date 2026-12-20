#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 八步 ⑥⑦：R12 之後的文檔更正（append-only）＋四件套同步＋審計器更新。

鐵律：原文一律不動；更正在文末以「§更正（R12）」節附註。
"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "131/131"

# ══ 1. 審計器：加入 R12 支、更新水位 ══════════════════════════
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"07_r8_ward_check", "08_r9_fish_numeric", "09_r10_routeA_consequence"]',
              '"07_r8_ward_check", "08_r9_fish_numeric", "09_r10_routeA_consequence",\n         "11_r12_m52_absorption"]')
t = t.replace('chk("B2 水位合計 = 116/116（四件套宣稱值）", (tot_pass, tot_all) == (116, 116),',
              'chk("B2 水位合計 = 131/131（四件套宣稱值）", (tot_pass, tot_all) == (131, 131),')
t = t.replace('not p.startswith(("93_", "94_",', 'not p.startswith(("92_", "93_", "94_",')
t = t.replace('if stem.startswith(("94_", "95_",', 'if stem.startswith(("94_", "95_",')
t = t.replace('"9 支全對"', '"%d 支全對" % len(CANON)').replace('"；".join(mism) if mism else "%d 支全對" % len(CANON))',
              '"；".join(mism) if mism else "%d 支全對" % len(CANON))')
t = t.replace('"9/9 一致"', '"%d/%d 一致" % (len(CANON), len(CANON))')
t = t.replace('"無（9/9 byte-identical）"', '"無（%d/%d byte-identical）" % (len(CANON), len(CANON))')
t = t.replace('"9 支全清"', '"%d 支全清" % len(CANON)')
t = t.replace('"；".join(hits) if hits else "9 支全清" % len(CANON)', '"；".join(hits) if hits else "%d 支全清" % len(CANON)')
t = t.replace('(wat not in t and "116/116" not in t)', '(wat not in t and "116/116" not in t)')
p.write_text(t)
print("audit updated")

# ══ 2. docs/02 更正 ══════════════════════════════════════════
p = ROOT / "docs" / "02_r1_q0_result.md"
t = p.read_text()
t += """
---

## §更正（R12，2026-12-14；append-only，原文不動）

```text
觸發：M52 回執（2026-12-14T01:18:52）機證 M50 R42 之 v₃ 取錯軸（φ → R5ᵀφ 之約定 vs fixed_space 用 fix(R5)），
      正確秩 = 2、單項關係 = Y22 = Y33。本輪 R1 之 tex3() 建於該錯關係上。

更正三處數字（結論不變）：
  T_v3 秩          3  ⟹  2          （G1.a）
  T_v3 每扇區參數  3  ⟹  2          （G3.e 封閉點集、G4.a 固定點維數之參數數）
  單項關係         Y33 = Y11  ⟹  Y22 = Y33   （§三 之空間定義）

不動（重算後同結論）：T_v3 非輻射封閉（Y²、Y_uY_d²、Y_d²Y_u、Y_uY_dY_u 皆出界）；
                      封閉子空間仍只有 1 維；合併秩、全對稱空間 7 維。

新增（修正基）：固定點條件 = 5 條件／4 參數，rank(J) = 3 ⟹ 解集 1 維（與舊基之 5/6 ⟹ 1 維同結論）。
★ 新結果：修正 v₃ 之退化軌跡恰兩方向 b/a ∈ {1/3, 1/√5}（disc 6 次齊次式之實根）。
證據：scripts/11_r12_m52_absorption.py（15/15）｜docs/23_r12_result.md｜data/11。
```
"""
p.write_text(t)
print("docs/02 corrected")

# ══ 3. docs/10 更正 ══════════════════════════════════════════
p = ROOT / "docs" / "10_r5_mt3_result.md"
t = p.read_text()
t += """
---

## §更正（R12，2026-12-14；append-only，原文不動）

```text
觸發：同 docs/02 §更正（M50 R42 之 v₃ 取錯軸）。

更正：J8 之反例係在 M50 R42 之（錯）T_v3 基上取得，具體矩陣元素值不再引用。
重驗（修正基）：T-M51c 之兩難【不變】——修正基仍非交換（6 個非零交換子元素）；
                比例情形仍必然交換 ⟹ V_CKM = 1 ⟹ 仍被排除。
⟹ 本輪結論（兩難定理）完全存活；只有「J8 之例」改以修正基陳述。
證據：scripts/11_r12_m52_absorption.py Z5／Z6.a（15/15）。
```
"""
p.write_text(t)
print("docs/10 corrected")

# ══ 4. docs/20 更正 ══════════════════════════════════════════
p = ROOT / "docs" / "20_r10_routeA_consequence.md"
t = p.read_text()
t += """
---

## §更正（R12，2026-12-14；append-only，原文不動）

```text
觸發一：M50 R42 之 v₃ 取錯軸（M52 機證）⟹ 本輪 §三 之例建於錯紋理。
觸發二：M52 回執之三項結論（見 docs/23 §一）：
   ① 6 條關係之身份 = 3 條 J1 恆等式 ＋ 3–4 條 J2 方向性質；零 J3（無外部輸入）
      ⟹ 【非擬合】，K5 不觸發 ⟹ 本輪 §四 末之「關鍵未解」已由 M52 答覆：關係【唔食】dof。
   ② 軸 no-go：任何 A₅ 對稱軸方向 ⟹ 一對夸克質量精確簡併 ⟹ 低 dof 之軸分枝全死。
   ③ 活分枝（一般方向）dof 6（實）對可觀測 7 ⟹ 名義預言 1。

更正（三處數字，非結論）：
  §三 例 |V_us| ≈ 0.30  ⟹  【作廢】（M50 錯紋理之產物）；
       修正基同型例（T3c(1,2)／T3c(2,−1)）之最大非對角混合 = 0.0269186（1↔3 旋轉）。
  §四 dof 帳「v₅ 4／v₃ 6 ⟹ 名義預言 5–6／3–4」⟹ 改為：
       「軸分枝 4（已死）／活分枝 6；對可觀測 7（實）⟹ 名義預言 1」。
  §二 Clebsch（3⊗3 = 1⊕3⊕5 vs 3⊗3′ = 4⊕5）⟹ 不動；但 M52 補：m = 2 時 3⊗3′ 亦給 3 個複參數
       ⟹「u/d 不同 rep」分枝唔令 dof 變差，只改結構（有無單態）。

不動（基底無關）：§一 之「單一最低階不變量 ⟹ Y_u ∝ Y_d ⟹ V_CKM = 1 ⟹ |V_us| 排除」——重驗成立。
★ 附帶新結果：修正 v₃ 之退化軌跡恰兩方向 b/a ∈ {1/3, 1/√5}（比「軸方向」更強）。
```
"""
p.write_text(t)
print("docs/20 corrected")

# ══ 5. 總帳 §十四 ════════════════════════════════════════════
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §十四 R12 輪（2026-12-14；append-only）— M52 回執吸納與受影響重算

```text
腳本 scripts/11_r12_m52_absorption.py（15/15 PASS；run1 13/14、run2 13/15、run3 crash 全凍結）
判據 docs/22_r12_prereg_frozen.md（★ 後驗補寫，判據內容未改）
結果 docs/23_r12_result.md

受影響範圍（八步 ⑥）：
  R1 秩／參數數／單項關係（3 處數字）⟹ 已更正 docs/02
  R5 J8 之例（矩陣元素）            ⟹ 已更正 docs/10（兩難定理不變）
  R10 例 |V_us| 0.30 ⟹ 0.0269；dof 帳 ⟹ 軸死／活 6／名義預言 1 ⟹ 已更正 docs/20
  其餘（R2 二分定理、R3 跑動、R6 hypercharge、R7–R9 極點）皆基底無關或與紋理無關 ⟹ 不動

★ 新結果（回饋 M52）：修正 v₃ 之退化軌跡恰 b/a ∈ {1/3, 1/√5}（特徵多項式判別式 6 次齊次式之實根）
★ 三主定理全存活：非封閉性、T-M51c 兩難、比例 ⟹ CKM = 1
```

### 水位（R12 後）

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＋ R8 7 ＋ R9 4 ＋ R10 12 ＋ R12 15 ＝ 131/131 PASS
```
"""
p.write_text(t)
print("ledger synced")

# ══ 6. final_result 補記六 ═══════════════════════════════════
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記六（2026-12-14，八步收尾 ④⑤⑥；append-only）— M52 回執吸納

```text
M52 回執（register 2026-12-14T01:18:52，v11→v11）三項：
  ① 6 條關係 = 3 條 J1 恆等式 ＋ 3–4 條 J2 方向性質；零 J3 ⟹ 非擬合 ⟹ K5 不觸發
     ⟹ 本記錄 R10 §四 之「關鍵未解」獲答：關係【唔食】dof
  ② 軸 no-go：軸方向 ⟹ 一對夸克質量精確簡併 ⟹ 低 dof 軸分枝全死
  ③ 活分枝 dof 6（實）對可觀測 7 ⟹ 名義預言 1
```

### 受影響重算（進本記錄，非轉發）

```text
R12 = scripts/11_r12_m52_absorption.py（15/15 PASS）
更正：T_v3 秩 3 ⟹ 2；單項關係 Y33=Y11 ⟹ Y22=Y33；R10 例 |V_us| 0.30 ⟹ 0.0269；
      dof 帳 ⟹ 軸分枝 4（已死）／活分枝 6／名義預言 1
存活：非封閉性、T-M51c 兩難、比例 ⟹ CKM=1、固定點解集正維（K5）
新結果：修正 v₃ 之退化軌跡恰兩方向 b/a ∈ {{1/3, 1/√5}}（回饋 M52）
```

### 水位

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＋ R8 7 ＋ R9 4 ＋ R10 12 ＋ R12 15 ＝ {WATER} PASS
```
"""
p.write_text(t)
print("final_result synced")

# ══ 7. SESSION_START §十五 ══════════════════════════════════
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §十五 R12：M52 回執吸納（2026-12-14；append-only）

```text
incoming：M52 → M51（2026-12-14T01:18:52）已吸納，處置如下
  ① 上游機證 M50 R42 之 v₃ 取錯軸 ⟹ 本記錄三個數字受影響 ⟹ 已重算並更正（docs/02、10、20）
  ② 三條主定理全存活；固定點解集仍正維（K5 不變）
  ③ 新結果回饋 M52：修正 v₃ 之退化軌跡恰 = b/a ∈ {{1/3, 1/√5}}（非「整個軸」）
產物：scripts/11_r12_m52_absorption.py（15/15）｜docs/22（判據，後驗補寫）｜docs/23（結果）
水位：{WATER}
```

### 每次開 session 先讀

```text
1. docs/07_synthesis_ledger.md（總帳，§十四 最新）
2. docs/23_r12_result.md（上游更正之影響與 old→new 對照）
3. register status --pid M51（incoming 是否再增）
```
"""
p.write_text(t)
print("SESSION_START synced")

# ══ 8. 01_problem_record §十七 ══════════════════════════════
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §十七 第八階段（append-only；R12 = M52 回執吸納）

```text
# 日期        輪  主題                                    產物                                   機核
12 2026-12-14 R12 M52 回執受影響範圍重算（八步⑥）           scripts/11｜docs/22/23｜data/11        15/15
```

### 一句

```text
M52 機證 M50 R42 之 v₃ 取錯軸 ⟹ 本記錄 R1/R5/R10 三個數字更正（秩 3⟹2、Y33=Y11⟹Y22=Y33、
R10 例 0.30⟹0.0269、dof 帳⟹ 軸死／活 6／名義預言 1）；三條主定理全存活；固定點解集仍正維。
新結果：修正 v₃ 之退化軌跡恰 b/a ∈ {{1/3, 1/√5}}（已 handoff 回 M52）。
水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ══ 9. README ════════════════════════════════════════════════
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 116/116 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12）",
              "機核 131/131 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15）")
t = t.replace("docs/21_audit_verify.md      全鏈 audit-verify（八步②③⑥，13/13）",
              "docs/21_audit_verify.md      全鏈 audit-verify（八步②③⑥，13/13）\n"
              "docs/22_r12_prereg_frozen.md R12 判據（Z1–Z7；★後驗補寫，三 run 凍結留痕）\n"
              "docs/23_r12_result.md        R12 結果：M52 回執 → 受影響重算（old→new 對照）")
t = t.replace("scripts/01..09               九輪主腳本", "scripts/01..11               十輪主腳本（含 R12 吸納）")
p.write_text(t)
print("README synced")
