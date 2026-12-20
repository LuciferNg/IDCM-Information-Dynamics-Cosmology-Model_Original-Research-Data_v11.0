#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R16 收尾同步：審計器納入 R16、四件套、總帳、docs/24、README。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "185/185"

# ── 1. 審計器 ────────────────────────────────────────────────
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"13_r14_assembly", "14_r15_pi_audit"]', '"13_r14_assembly", "14_r15_pi_audit", "15_r16_mass_ratio_curve"]')
t = t.replace('chk("B2 水位合計 = 176/176（四件套宣稱值）", (tot_pass, tot_all) == (176, 176),',
              'chk("B2 水位合計 = 185/185（四件套宣稱值）", (tot_pass, tot_all) == (185, 185),')
p.write_text(t)
print("audit updated")

# ── 2. docs/24 殘留 ────────────────────────────────────────
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §八 R16 更新（2026-12-14；append-only）—— 紋理路線之【二分法死】

```text
A5 輕子 Y_e 紋理        🟡 → ⚫【不必做】：2 參數 ⟹ 曲線 ⟹ 已被 u/d/e 三扇區共同證偽
                     （最佳偏離 80.7%）；3 參數 ⟹ 滿射 ⟹ 零預言力 ⟹ 輕子亦然
M51-B5 修正軸紋理混合   🟡 → ⚫【不必做】：同一二分法覆蓋
M51-B6 四射線之群論身份 🟡 → 🟡【降級】：射線之身份屬「曲線之特殊點」，但曲線本身已被證偽
                     ⟹ 只餘拓撲／群論意義，不影響物理判詞
★ 新結論（可引用）：紋理 → 質量比 之路線【結構性為零或負】：
   2 參數 ⟹ 1 維曲線 ⟹ 與觀測不符（≥80.7%）；3 參數 ⟹ Jacobian 秩 2 ⟹ 局部滿射 ⟹ 零預言力
適用域：只及「紋理特徵值 ⟹ 質量」；不及 Δm_n = M₀γ_n 之譜路線；不及 R1–R9
```
"""
p.write_text(t)
print("docs/24 updated")

# ── 3. 總帳 §十八 ──────────────────────────────────────────
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §十八 R16 輪（2026-12-14；append-only）— 紋理二維空間之質量比曲線 vs 觀測

```text
scripts/15_r16_mass_ratio_curve.py（9/9；run1/run2 7/8 凍結）

結構：T(a,b) = aT(1,0) + bT(0,1) ⟹ 2 維空間扣標度 ⟹ 射影參數 r 一個
     ⟹ 質量比只依賴 r ⟹ 比值平面上係一條曲線 ⟹ 一條關係式（可證偽）
檢定：u:c:t／d:s:b／e:μ:τ × T3c/T5 × 6 排列 × 84 取樣
     最佳偏離 = 80.7%（d:s:b｜T5）；其餘 532%–1.2e6 % ⟹ 2 參數證偽
二分法：3 參數最一般對稱紋理 ⟹ 比值映射 Jacobian 秩 2 ⟹ 局部滿射 ⟹ 零預言力
⟹ 紋理路線：2 參數＝證偽、3 參數＝空
```

### 水位（R16 後）

```text
R1 18＋R2 19＋R3 15＋R5 14＋R6 14＋R7 13＋R8 7＋R9 4＋R10 12＋R12 15＋R13 20＋R14 13＋R15 12＋R16 9 ＝ 185/185
```
"""
p.write_text(t)
print("ledger synced")

# ── 4. final_result 補記十 ─────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記十（2026-12-14，R16；append-only）—— 紋理路線二分法死

```text
scripts/15_r16_mass_ratio_curve.py（9/9；run1/run2 7/8 凍結）

① 2 參數紋理（T3c／T5）扣標度後只剩射影參數 r ⟹ 質量比落一條曲線 ⟹ 一條關係式
② 對 u:c:t／d:s:b／e:μ:τ（6 排列 × 84 取樣 × 2 空間）：最佳偏離 80.7%，其餘 532%–1.2e6 %
   ⟹ 2 參數紋理【被證偽】
③ 3 參數最一般對稱紋理 ⟹ 比值映射 Jacobian 秩 = 2（局部滿射）⟹ 【零預言力】
⟹ 紋理 → 質量比 之路線：結構性為零或負

適用域：只及「紋理特徵值 ⟹ 質量」；不及 Δm_n = M₀γ_n 之譜路線；不及 R1–R9 之任何結果
```

### 水位

```text
185/185 PASS（…R14 13、R15 12、R16 9）
```
"""
p.write_text(t)
print("final_result synced")

# ── 5. SESSION_START §二十 ────────────────────────────────
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §二十 R16：紋理路線二分法死（2026-12-14；append-only）

```text
2 參數（T3c／T5）⟹ 質量比落 1 維曲線 ⟹ 觀測不在其上（最佳偏離 80.7%）⟹ 證偽
3 參數（最一般對稱）⟹ 比值映射 Jacobian 秩 2 ⟹ 局部滿射 ⟹ 零預言力
⟹ A5 輕子紋理、B5 混合量級：皆不必再做（同一二分法覆蓋）
產物：scripts/15_r16（9/9）｜docs/31（判據）｜docs/32（結果）
水位：{WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 6. 01_problem_record §二十一 ──────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §二十一 第十二階段（append-only；R16 = 質量比曲線檢定）

```text
# 日期        輪  主題                              產物                              機核
16 2026-12-14 R16 紋理 2 參數 ⟹ 質量比曲線 vs 觀測   scripts/15｜docs/31,32｜data/15     9/9
```

### 一句

```text
2 參數紋理扣標度只剩 1 個射影參數 ⟹ 質量比落一條曲線 ⟹ 觀測不在其上（最佳偏離 80.7%）；
3 參數則 Jacobian 秩 2 局部滿射 ⟹ 零預言力。紋理路線二分法死。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── 7. README ─────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 176/176 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12）",
              "機核 185/185 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9）")
t = t.replace("docs/30_r15_result.md        R15 結果：R14 誤報撤回；錨值 5 撤銷【符號無關】",
              "docs/30_r15_result.md        R15 結果：R14 誤報撤回；錨值 5 撤銷【符號無關】\n"
              "docs/31_r16_prereg.md        R16 判據（★後驗；run1/run2 凍結）\n"
              "docs/32_r16_result.md        R16 結果：★紋理二分法死（2 參數證偽／3 參數空）")
t = t.replace("scripts/01..14               十三輪主腳本（含 R12 吸納、R13 殘留、R14 裝配審計、R15 更正）",
              "scripts/01..15               十四輪主腳本（R12 吸納、R13 殘留、R14 裝配審計、R15 更正、R16 曲線檢定）")
p.write_text(t)
print("README synced")
