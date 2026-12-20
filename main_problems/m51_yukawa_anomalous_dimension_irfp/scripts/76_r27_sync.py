#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R27 收尾同步。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "272/272"

p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"23_r24_masters", "24_r26_master_numeric"]',
              '"23_r24_masters", "24_r26_master_numeric", "25_r27_assembly_algebra"]')
t = t.replace('chk("B2 水位合計 = 262/262（四件套宣稱值）", (tot_pass, tot_all) == (262, 262),',
              'chk("B2 水位合計 = 272/272（四件套宣稱值）", (tot_pass, tot_all) == (272, 272),')
t = t.replace('not p.startswith(("77_", "78_",', 'not p.startswith(("76_", "77_", "78_",')
p.write_text(t)
print("audit updated")

p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §十九 R27 更新（2026-12-19；append-only）—— 組裝規則已閉 ＋ 兩條預言

```text
A6 MT2  🟡（僅餘 C_{2,1} 之逐圖計算）

★ 組裝規則（RGE 逐階匹配，符號精確）：
   β_n = 2n·C_{n,1}   ⟹  β_1 = 2C_{1,1}（R18 之「β = 2a₁」升為一般式）；β_2 = 4C_{2,1}
   一致性條件：C_{2,2} = (3/4)C_{1,1}β_1 = (3/2)C_{1,1}²
★ 校準閘：λφ⁴ C_{1,1} = 3/2 ⟹ β_1 = 3（與 R18 獨立機核一致）
★ 兩條可證偽預言（下輪驗收閘）：
   夸克（a₁ = 5/2）C_{2,2} = 75/8 ｜輕子（a₁ = 11/6）C_{2,2} = 121/24
★ a² 階秩 = 1 < 2 ⟹ C_{2,1} 由 RGE 定不出 ⟹ 必須逐圖（64 張圖中不可約者 × 3 族 master）
⟹ β_2 仍未得；但工作範圍與驗收標準皆已固定
```

### 殘留現況（R27 後）

```text
A6 🟡（僅餘 C_{2,1} 圖計算）｜B2 🟡（上游）｜其餘全部 ✅
```
"""
p.write_text(t)
print("docs/24 updated")

p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §二十八 R27 輪（2026-12-19；append-only）— 組裝代數

```text
scripts/25_r27_assembly_algebra.py（10/10）

RGE（y₀ = μ^ε y Z_y）逐階匹配：β_1 = 2C_{1,1}；C_{2,2} = (3/4)C_{1,1}β_1；β_2 = 4C_{2,1}
一般式 β_n = 2n·C_{n,1}
校準：λφ⁴ C_{1,1} = 3/2 ⟹ β_1 = 3（R18 一致）
預言：夸克 C_{2,2} = 75/8；輕子 121/24
欠定：a² 階秩 1 < 2 ⟹ C_{2,1} 須逐圖
⟹ 規則閉、閘備、預言立；β_2 仍未得
```

### 水位（R27 後）

```text
…R26 7＋R27 10 ＝ 272/272
```
"""
p.write_text(t)
print("ledger synced")

p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記二十（2026-12-19，R27；append-only）—— 組裝規則已閉

```text
scripts/25_r27_assembly_algebra.py（10/10）

RGE 逐階匹配：β_n = 2n·C_{{n,1}}（β_1 = 2C_{{1,1}}；β_2 = 4C_{{2,1}}）
一致性：C_{{2,2}} = (3/4)C_{{1,1}}β_1 = (3/2)C_{{1,1}}²
校準閘：λφ⁴ C_{{1,1}} = 3/2 ⟹ β_1 = 3（與 R18 一致）
★ 預言（下輪驗收閘）：夸克 C_{{2,2}} = 75/8；輕子 = 121/24
a² 階秩 1 < 2 ⟹ C_{{2,1}} 欠定，須逐圖（不可約 25 張 × 3 族 master）
⟹ β_2 仍未得；但規則、閘、預言皆備
```

### 水位

```text
272/272 PASS
```
"""
p.write_text(t)
print("final_result synced")

p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §三十一 R27：組裝規則已閉（2026-12-19；append-only）

```text
β_n = 2n·C_{{n,1}}；C_{{2,2}} = (3/2)C_{{1,1}}²；校準 λφ⁴ ⟹ β_1 = 3 ✓
★ 預言：夸克 C_{2,2} = 75/8；輕子 121/24（下輪驗收閘）
C_{2,1} 由 RGE 欠定 ⟹ 須逐圖（剩最後一步）
產物：scripts/25（10/10）｜docs/52｜docs/53｜水位 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §三十二 第二十三階段（append-only；R27 = 組裝代數）

```text
# 日期        輪  主題                      產物                              機核
27 2026-12-19 R27 組裝規則 + 兩條預言          scripts/25｜docs/52,53｜data/25    10/10
```

### 一句

```text
β_n = 2n·C_{{n,1}}；閘 = 75/8（夸克）；剩 C_{{2,1}} 之逐圖分子代數。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 262/262 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7）",
              "機核 272/272 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7、R27 10）")
t = t.replace("docs/51_r26_result.md        R26 結果：★master 封閉式已獨立核（MC＋GL 兩路）",
              "docs/51_r26_result.md        R26 結果：★master 封閉式已獨立核（MC＋GL 兩路）\n"
              "docs/52_r27_prereg.md        R27 判據（★後驗）\n"
              "docs/53_r27_result.md        R27 結果：組裝規則 β_n = 2nC_{n,1}；預言 75/8、121/24")
t = t.replace("scripts/01..24               二十三輪主腳本（…R24 master 解析式、R26 數值驗證）",
              "scripts/01..25               二十四輪主腳本（…R26 數值驗證、R27 組裝代數）")
p.write_text(t)
print("README synced")
