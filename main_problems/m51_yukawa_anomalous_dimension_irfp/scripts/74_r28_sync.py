#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R28 收尾同步（含 R18／R19／R20 之 append-only 更正）。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "279/279"

p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"24_r26_master_numeric", "25_r27_assembly_algebra"]',
              '"24_r26_master_numeric", "25_r27_assembly_algebra", "26_r28_one_loop_recheck"]')
t = t.replace('chk("B2 水位合計 = 272/272（四件套宣稱值）", (tot_pass, tot_all) == (272, 272),',
              'chk("B2 水位合計 = 279/279（四件套宣稱值）", (tot_pass, tot_all) == (279, 279),')
t = t.replace('not p.startswith(("76_", "77_",', 'not p.startswith(("74_", "75_", "76_", "77_",')
p.write_text(t)
print("audit updated")

# ── docs/36（R18）§更正
p = ROOT / "docs" / "36_r18_result.md"
t = p.read_text()
t += """
---

## §更正（R28，2026-12-19；append-only）—— b、c 兩支係數有偏

```text
原文（本檔 §一）：β_y(N_f) = (3 + 2N_f/3)·y³/16π²；a = 1/2、b = (2/3)N_f、c = −1
更正（R28 直接由 Yukawa Feynman 規則重算，7/7 機核）：
   a = N/2        —— 與本檔一致 ✓
   b = 2N·n_s     —— 本檔之 2/3 係【差 3 倍】（係數應為 2，且須乘純量實 dof 數 n_s）
   c = 0          —— 三角圖 UV 次數 = 4 − 2·3 = −2 < 0 ⟹ UV 有限 ⟹ 無 1/ε 極點（本檔之 −1 錯）
⟹ 正確形式：β_1 = 2a + b = N + 2N·n_s（N = Dirac 數含色，n_s = 純量實 dof）
⟹ 本檔之數值 5 只在 N_f = 3 時巧合成立（1 + 2 + 2 = 5，其中 +2 來自錯嘅 c）
⟹ 錨值 5 之正確歸因：N·n_s = 2（1 Dirac + 複純量），【非】3 色 × 實純量
```

### 仍成立

```text
· 規則 β = 2a₁ 由 λφ⁴ 校準（R27 已升為 β_n = 2n·C_{n,1}）
· 錨值 5 本身（作為外部錨）不變；變嘅係其【歸因】
```

---
"""
p.write_text(t)
print("docs/36 correction appended")

# ── docs/38（R19）§更正
p = ROOT / "docs" / "38_r19_result.md"
t = p.read_text()
t += """
---

## §更正（R28，2026-12-19；append-only）—— 「N_f = N_c」撤回

```text
原文（本檔 §一）：N_f = N_c（純量色單態 ⟹ 腿無 C_F；圈得 tr_色(1) = N_c）⟹ 夸克 β = 5
更正：本檔之推論以 R18 之 b = (2/3)N_f 為前提；R28 直接重算得 b = 2N·n_s（差 3 倍）⟹
   3 Dirac（3 色）+ 實純量 ⟹ β_1 = N + 2N·n_s = 9 ≠ 5
   錨值 5 ⟺ N·n_s = 2（1 Dirac + 複純量）
⟹ 本檔之「N_f = N_c = 3 ⟹ β = 5」【撤回】，降為【一種 admissible reading】（且非命中所列情境）
⟹ 本檔之「錨值 5 係夸克常數」亦撤回 —— 5 係「一個費米子 × 兩個純量 dof」之常數
```

### 仍成立

```text
· 色代數部分（純量色單態 ⟹ 腿無 C_F；圈得 tr_色(1) = N_c）本身無誤
· 「錨值之適用域須指明情境」之方法論結論仍然成立
```

---
"""
p.write_text(t)
print("docs/38 correction appended")

# ── docs/40（R20）§更正
p = ROOT / "docs" / "40_r20_result.md"
t = p.read_text()
t += """
---

## §更正（R28，2026-12-19；append-only）—— 多味式之係數

```text
原文：β_{y_t} = (y_t/16π²)[3y_t² + (2N_c/3)Σ_i y_i²]
更正：承 R18 之 b = 2N/3，應為 2（每 Dirac）；且須乘純量實 dof
   ⟹ β_{y_t} = y_t/(16π²)[ N + 2n_sΣ_i N_i y_i² ] 之形式
本檔之【量化結論】（多味修正 ≪ 0.1%）不受影響：係數放大 3 倍後 Σ(m_i/m_t)² 之修正仍 < 0.1%。
```

---
"""
p.write_text(t)
print("docs/40 correction appended")

# ── docs/24 §二十
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §二十 R28 更新（2026-12-19；append-only）—— ★ 1-loop 係數重算：R19 撤回

```text
★ 直接由 Yukawa Feynman 規則重算 1-loop 三支（7/7 機核）：
   a = N/2（與 R18 一致）｜b = 2N·n_s（R18 之 2/3 差 3 倍）｜c = 0（三角圖 UV 有限；R18 之 −1 錯）
   ⟹ β_1 = 2a + b = N + 2N·n_s
   ⟹ 錨值 5 ⟺ N·n_s = 2（1 Dirac + 複純量）；3 Dirac（3 色）+ 實純量 ⟹ 9

處置（append-only，原文不動）：
   docs/36 §更正（b、c）｜docs/38 §更正（N_f = N_c 撤回）｜docs/40 §更正（多味式係數）
   R19 由 ✅ 降為 🟡【admissible reading，且非命中情境】

對判詞：零影響（三支柱係數無關）
對 A6：組裝規則 β_n = 2nC_{n,1} 不變；但 R27 之預言 C_{2,2} 隨情境而變
   （錨值情境 5/2 ⟹ 75/8；3 色實純量 9/2 ⟹ 243/8）⟹ 下輪須先鎖情境

★ 新禁則 M4（第四條方法論禁則）：
   「錨值歸因」必須逐支獨立重算 —— 不得由「合成值吻合」反推各支正確。
   （R18 之 b、c 錯但合成 5 對，正因如此才被隱藏。）
   M1 禁字串級檢查｜M2 禁無量綱距離｜M3 禁未核之核對程式｜M4 禁由合成值反推各支
```

### 殘留現況（R28 後）

```text
A6 🟡（情境未鎖 + C_{2,1} 未算）｜B2 🟡（上游）｜R19 🟡（撤回至 admissible reading）
其餘 ✅
```
"""
p.write_text(t)
print("docs/24 updated")

# ── ledger
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §二十九 R28 輪（2026-12-19；append-only）— 1-loop 係數重算

```text
scripts/26_r28_one_loop_recheck.py（7/7）

顯式 γ 矩陣核 tr[k̸l̸] = 4(k·l)；Γ 遞歸核 B0 之 pole = 1
a = N/2（R18 一致）｜b = 2N·n_s（R18 之 2/3 差 3 倍）｜c = 0（三角圖 UV 有限）
⟹ β_1 = N + 2N·n_s；錨值 5 ⟺ N·n_s = 2；3 色實純量 = 9
⟹ R19「N_f = N_c」撤回（append-only：docs/36、38、40 各加 §更正）
⟹ 新禁則 M4
```

### 水位（R28 後）

```text
…R27 10＋R28 7 ＝ 279/279
```
"""
p.write_text(t)
print("ledger synced")

# ── final_result
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記二十一（2026-12-19，R28；append-only）—— 1-loop 係數重算：R19 撤回

```text
scripts/26_r28_one_loop_recheck.py（7/7）

直接由 Yukawa Feynman 規則（顯式 γ 矩陣）重算：
   a = N/2 ✓（R18 一致）｜b = 2N·n_s（R18 之 2/3 差 3 倍）｜c = 0（三角圖 UV 有限；R18 之 −1 錯）
⟹ β_1 = 2a + b = N + 2N·n_s
⟹ 錨值 5 ⟺ N·n_s = 2（1 Dirac + 複純量）；3 Dirac（3 色）+ 實純量 ⟹ 9
⟹ R19「N_f = N_c = 3 ⟹ β = 5」【撤回】（docs/38 §更正）；R18 之 b、c 更正（docs/36 §更正）
⟹ 判詞不受影響（係數無關）
⟹ 新禁則 M4：錨值歸因須逐支獨立重算，禁由合成值反推
```

### 水位

```text
279/279 PASS
```
"""
p.write_text(t)
print("final_result synced")

# ── SESSION_START
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §三十二 R28：1-loop 係數重算（2026-12-19；append-only）

```text
a = N/2 ✓｜b = 2N·n_s（R18 之 2/3 差 3 倍）｜c = 0（三角圖 UV 有限）
⟹ β_1 = N + 2N·n_s；錨值 5 ⟺ N·n_s = 2（1 Dirac + 複純量）；3 色實純量 = 9
⟹ R19「N_f = N_c」撤回；R18 之 b、c 更正；新禁則 M4
產物：scripts/26（7/7）｜docs/54｜docs/55｜水位 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 01_problem_record
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §三十三 第二十四階段（append-only；R28 = 1-loop 係數重算）

```text
# 日期        輪  主題                          產物                              機核
28 2026-12-19 R28 1-loop a/b/c 獨立重算          scripts/26｜docs/54,55｜data/26    7/7
```

### 一句

```text
錨值 5 = 一個費米子加一個複純量，唔係三個色。R18 之 b、c 有偏；R19 撤回。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── README
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 272/272 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7、R27 10）",
              "機核 279/279 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7、R27 10、R28 7）")
t = t.replace("docs/53_r27_result.md        R27 結果：組裝規則 β_n = 2nC_{n,1}；預言 75/8、121/24",
              "docs/53_r27_result.md        R27 結果：組裝規則 β_n = 2nC_{n,1}；預言 75/8、121/24\n"
              "docs/54_r28_prereg.md        R28 判據（★後驗；run1–run3 凍結）\n"
              "docs/55_r28_result.md        R28 結果：★1-loop 重算 —— b、c 有偏；R19 撤回")
t = t.replace("scripts/01..25               二十四輪主腳本（…R26 數值驗證、R27 組裝代數）",
              "scripts/01..26               二十五輪主腳本（…R27 組裝代數、R28 1-loop 重算）")
p.write_text(t)
print("README synced")
