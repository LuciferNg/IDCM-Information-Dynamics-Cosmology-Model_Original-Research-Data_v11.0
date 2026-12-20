#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R14 收尾同步（append-only）：審計器納入 R14、四件套、總帳、docs/14 更正、docs/24 狀態。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "164/164"

# ── 1. 審計器 ────────────────────────────────────────────────
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"11_r12_m52_absorption", "12_r13_residuals"]',
              '"11_r12_m52_absorption", "12_r13_residuals", "13_r14_assembly"]')
t = t.replace('chk("B2 水位合計 = 151/151（四件套宣稱值）", (tot_pass, tot_all) == (151, 151),',
              'chk("B2 水位合計 = 164/164（四件套宣稱值）", (tot_pass, tot_all) == (164, 164),')
t = t.replace('not p.startswith(("91_", "92_",', 'not p.startswith(("90_", "91_", "92_",')
p.write_text(t)
print("audit updated")

# ── 2. docs/14（R7）附註更正 ─────────────────────────────────
p = ROOT / "docs" / "14_r7_f7_poles_result.md"
t = p.read_text()
t += """
---

## §更正（R14，2026-12-14；append-only，原文不動）—— 判詞由「不通過」改判【檢定無效】

```text
審計（scripts/13_r14_assembly.py，13/13）讀本檔所用之原腳本，機核三點：
① λφ⁴ 校準含每通道 1/2 對稱因子（N6 之「三通道各 1/2」）⟹ 通過標準值 +3 ✓
② 純量自能 π = −4∫₀¹x(1−x)dx（N4）【不含】1/2 —— 實純量兩個 φ 腳之對稱因子
③ 費米自能（∫₀¹x dx，對稱因子 1）與三角圖（2∫δ(1−Σx) = 1，對稱因子 1）皆正確
⟹ 兩邊非同一規則：λφ⁴ 有 1/2、π 無 1/2 ⟹「裝配檢定」不對稱 ⟹ 判【無效】，非【不通過】。

量化：若 π 依同一規則除 2 ⟹ total = −2/3 ⟹ β = −4/3（非 −5/3）。
⟹ N8′ 之「差恰為因數 3」診斷【撤銷】：該因數出自未對稱化之 π。

不動：σ = 1/2、π = −2/3、F = −1 之極點係數本身（大小已由 R9 數值獨立驗）；
      錨值 5 仍屬外部輸入（R13 Z8：需單通道重數 ≥ 5，物理不可達）；
      本記錄 negative 判詞（三支柱）不受影響。
```
"""
p.write_text(t)
print("docs/14 corrected")

# ── 3. docs/24 殘留狀態 ─────────────────────────────────────
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §六 R14 更新（2026-12-14；append-only）

```text
A1 錨值 5                    🟡 → 🔴【檢定無效】：R7 之「β_naive=−5/3 ≠ 5 ⟹ 不通過」不對稱
                              （λφ⁴ 含 1/2 對稱因子、π 不含）⟹ 判檢定無效；−5/3 之推論撤銷
                              ⟹ 錨值仍屬外部輸入；任何「不通過」結論不得引用
新開放 M51-C1：四圖表重建      🔴 需逐圖固定（diagram／symmetry／master index n／相對符號），
                              再以 λφ⁴ 過閘後方可重算 β；本輪已列清單（docs/28 §三）
新開放 M51-C2：錨值之來源      🔴 5 若真係外部文獻值，須指明模型（實/複純量、N_f、色）；
                              本記錄 v2 已證：五個自然變體皆不給 5
本輪自身之錯（v1）            已凍結：漏 1/2 對稱因子 ⟹ 校準閘不過 ⟹ 不發佈（同類錯，方向相反）
```
"""
p.write_text(t)
print("docs/24 updated")

# ── 4. 總帳 §十六 ──────────────────────────────────────────
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §十六 R14 輪（2026-12-14；append-only）— A1：檢定無效之判定

```text
scripts/13_r14_assembly.py（13/13；v1 4/17 凍結）｜判據 docs/27｜結果 docs/28

判定：R7 之「裝配檢定不通過」⟹ 【檢定無效】。理由（機核讀原檔）：
  λφ⁴ 校準含每通道 1/2 對稱因子；Yukawa 純量自能 π = −4∫x(1−x) 不含實純量之 1/2
  ⟹ 不對稱比較 ⟹ β = −5/3 與錨值 5 之「差異」不成立
同一規則下：total = −2/3 ⟹ β = −4/3；N8′ 之「因數 3」診斷撤銷

本輪自身失敗（v1）：漏 1/2 ⟹ 自己嘅 λφ⁴ 閘不過 ⟹ 不發佈係數（與 R7 同類錯、方向相反）

不動：σ、π、F 之大小（R9 已獨立數驗）；錨值 5 仍外部輸入；negative 判詞三支柱
```

### 水位（R14 後）

```text
R1 18＋R2 19＋R3 15＋R5 14＋R6 14＋R7 13＋R8 7＋R9 4＋R10 12＋R12 15＋R13 20＋R14 13 ＝ 164/164
```
"""
p.write_text(t)
print("ledger synced")

# ── 5. final_result 補記八 ─────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記八（2026-12-14，R14；append-only）—— A1：R7 之裝配檢定判【無效】

```text
scripts/13_r14_assembly.py（13/13；v1 4/17 凍結不發佈）

判：R7「β_naive = −5/3 ≠ 錨 5 ⟹ 不通過」⟹ 【檢定無效】
   λφ⁴ 校準含每通道 1/2 對稱因子；Yukawa 純量自能 π = −4∫₀¹x(1−x) 不含實純量 1/2
   ⟹ 兩邊不同規則 ⟹ 比較不成立
   同規則下 total = −2/3 ⟹ β = −4/3；「差恰為因數 3」之診斷撤銷

不動：σ/π/F 之大小（R9 數值獨立驗）；錨值 5 仍屬外部輸入（R13 Z8）；
      本記錄 negative 判詞（b₀b₁=182、後果被 10⁴ 級否證、解集正維）不受影響。

新開放：C1 四圖表重建（已列四欄清單）｜C2 錨值 5 之模型歸屬（五變體皆不給 5）
本輪自身之錯：v1 漏 1/2 ⟹ 校準閘不過 ⟹ 零係數發佈（禁發佈未過閘之數）
```

### 水位

```text
164/164 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13）
```
"""
p.write_text(t)
print("final_result synced")

# ── 6. SESSION_START §十八 ─────────────────────────────────
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §十八 R14：A1 攻堅 —— 檢定無效（2026-12-14；append-only）

```text
判：R7 之「裝配檢定不通過（β_naive = −5/3 ≠ 錨 5）」⟹ 【無效】
   因 λφ⁴ 校準含每通道 1/2 對稱因子，而 Yukawa 純量自能 π = −4∫x(1−x) 不含實純量 1/2
同規則下：β = −4/3；「因數 3」診斷撤銷
本輪自身錯（v1 4/17）：漏 1/2 ⟹ 校準閘不過 ⟹ 零係數發佈

產物：scripts/13_r14_assembly.py（13/13）｜docs/27（判據）｜docs/28（結果）
下次接手先讀 docs/28 §三 之四圖表，再決定係咪重算 β（需先過 λφ⁴ 閘）
水位：{WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 7. 01_problem_record §十九 ─────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §十九 第十階段（append-only；R14 = A1 攻堅）

```text
# 日期        輪  主題                          產物                              機核
14 2026-12-14 R14 R7 裝配檢定之有效性審計        scripts/13｜docs/27,28｜data/13   13/13
```

### 一句

```text
R7 之「不通過」判【無效】：λφ⁴ 校準含 1/2 對稱因子、Yukawa 純量自能不含 ⟹ 不對稱比較。
同規則下 β = −4/3（非 −5/3），「差一個 3」之診斷撤銷。錨值 5 仍屬外部輸入。
水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── 8. README ──────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 151/151 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20）",
              "機核 164/164 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13）")
t = t.replace("docs/26_r13_result.md        R13 結果：A3／A7 收口（四射線清單、民主型、秩一型、黃金方向）",
              "docs/26_r13_result.md        R13 結果：A3／A7 收口（四射線清單、民主型、秩一型、黃金方向）\n"
              "docs/27_r14_prereg.md        R14 判據（★後驗；v1 4/17 凍結留痕）\n"
              "docs/28_r14_result.md        R14 結果：R7 裝配檢定判【無效】（對稱因子不對稱）")
t = t.replace("scripts/01..12               十一輪主腳本（含 R12 吸納、R13 殘留攻堅）",
              "scripts/01..13               十二輪主腳本（含 R12 吸納、R13 殘留、R14 裝配審計）")
p.write_text(t)
print("README synced")
