#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R24 收尾同步。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "255/255"

p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"21_r22_ray_group", "22_r23_two_loop_census"]',
              '"21_r22_ray_group", "22_r23_two_loop_census", "23_r24_masters"]')
t = t.replace('chk("B2 水位合計 = 250/250（四件套宣稱值）", (tot_pass, tot_all) == (250, 250),',
              'chk("B2 水位合計 = 255/255（四件套宣稱值）", (tot_pass, tot_all) == (255, 255),')
t = t.replace('not p.startswith(("81_", "82_",', 'not p.startswith(("79_", "80_", "81_", "82_",')
p.write_text(t)
print("audit updated")

p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §十六 R24 更新（2026-12-14；append-only）—— A6 第二階段：master 解析式

```text
A6 MT2  🟡（未閉）→ 🟡（進展：master 解析式已推導，但未獨立核）

★ 封閉式（推導級）：
   I(ν₁,ν₂,ν₃) = (4π)^{−D}(p²)^{D−Σν}·ΠΓ(D/2−ν_i)·Γ(Σν−D) / [ΠΓ(ν_i)·Γ(3D/2−Σν)]
   推導：k-積分為 1-loop bubble（外動量 l+p）⟹ l-積分再為 bubble
   機核：Z1 step1×step2 ≡ 封閉式（差 = 0）；Z2 六置換 6/6；Z3 手算 1/ε = −1/4 命中
   結構：1/ε² ⟺ 指數 2（雙重傳播子 ⟹ 子發散）；(1,1,1) 只有單極點

★ 但【未獨立核】：直接數值 quadrature（角點奇異）與手推 IBP（指數指派錯）兩路皆失敗
   ⟹ 標「推導級，未獨立核」⟹【不得用於下游組裝】；β^(2) 仍然未得

A6 之剩餘（更新）：
   ① 封閉式之獨立驗證（sector decomposition / Mellin–Barnes）
   ② 組裝：2-loop 版之腿相減 + β = 2a₁ 校準閘
```

### 殘留現況（R24 後）

```text
A6 🟡（唯一未閉；兩步：驗證 master + 組裝）｜其餘全部 ✅｜C①–C④ 明示｜B3（M50 側）
```
"""
p.write_text(t)
print("docs/24 updated")

p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §二十六 R24 輪（2026-12-14；append-only）— A6 第二階段：master 解析式

```text
scripts/23_r24_masters.py（5/5；run1 崩潰、run2 2 FAIL、run3 IBP 核失敗，皆凍結）

封閉式：I(ν₁,ν₂,ν₃) = (4π)^{−D}(p²)^{D−Σν}ΠΓ(D/2−ν_i)Γ(Σν−D)/[ΠΓ(ν_i)Γ(3D/2−Σν)]
推導：sequential 1-loop bubbles（k 先，外動量 l+p）
核：Z1 逐階恆等（差=0）｜Z2 六置換 6/6｜Z3 手算 1/ε(1,1,1) = −1/4 命中
結構：1/ε² ⟺ 雙重傳播子（指數 2）
未過：直接數值 quadrature、手推 IBP ⟹ 標【推導級，未獨立核】⟹ 不用於組裝
```

### 水位（R24 後）

```text
…R22 9＋R23 7＋R24 5 ＝ 255/255
```
"""
p.write_text(t)
print("ledger synced")

p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記十八（2026-12-14，R24；append-only）—— A6 第二階段

```text
scripts/23_r24_masters.py（5/5）

封閉式（推導級）：I(ν₁,ν₂,ν₃) = (4π)^{{−D}}(p²)^{{D−Σν}}ΠΓ(D/2−ν_i)Γ(Σν−D)/[ΠΓ(ν_i)Γ(3D/2−Σν)]
機核：逐階恆等（差 = 0）、六置換 6/6、手算 1/ε(I(1,1,1)) = −1/4 命中
結構：1/ε² ⟺ 指數 2（雙重傳播子 ⟹ 子發散）
★ 未獨立核：數值 quadrature（角點奇異）與手推 IBP（自身錯）皆失敗
⟹ 標「推導級，未獨立核」⟹ 不用於組裝；β^(2) 未得
⟹ A6 剩餘 = ① 獨立驗證 master ② 2-loop 組裝 + 校準閘
```

### 水位

```text
255/255 PASS
```
"""
p.write_text(t)
print("final_result synced")

p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §二十八 R24：A6 第二階段（2026-12-14；append-only）

```text
master 封閉式已推導（sequential bubbles），機核 5/5：逐階恆等、六置換、手算 −1/4 全中
但數值／IBP 獨立核皆失敗 ⟹ 標【推導級，未獨立核】⟹ 不用於組裝
A6 剩餘：① 驗證 master（sector decomposition / Mellin–Barnes）② 2-loop 組裝
產物：scripts/23（5/5）｜docs/47｜docs/48｜水位 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §二十九 第二十階段（append-only；R24 = A6 第二階段）

```text
# 日期        輪  主題                          產物                              機核
24 2026-12-14 R24 master 解析式（推導級）        scripts/23｜docs/47,48｜data/23    5/5
```

### 一句

```text
master 有解析式，逐階恆等、六置換、手算 −1/4 全中 —— 但數值與 IBP 兩路獨立核都失敗，
所以只能掛「推導級」。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 250/250 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7）",
              "機核 255/255 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5）")
t = t.replace("docs/46_r23_result.md        R23 結果：A6 第一階段 —— 64 張 2-loop 圖列舉、3 族 master 殘留",
              "docs/46_r23_result.md        R23 結果：A6 第一階段 —— 64 張 2-loop 圖列舉、3 族 master 殘留\n"
              "docs/47_r24_prereg.md        R24 判據（★後驗；run1–run3 凍結）\n"
              "docs/48_r24_result.md        R24 結果：A6 第二階段 —— master 解析式（推導級，未獨立核）")
t = t.replace("scripts/01..22               二十一輪主腳本（…R22 射影作用、R23 2-loop 列舉）",
              "scripts/01..23               二十二輪主腳本（…R23 2-loop 列舉、R24 master 解析式）")
p.write_text(t)
print("README synced")
