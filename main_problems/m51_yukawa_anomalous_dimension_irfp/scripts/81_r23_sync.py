#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R23 收尾同步。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "250/250"

p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"20_r21_kappa_moot", "21_r22_ray_group"]',
              '"20_r21_kappa_moot", "21_r22_ray_group", "22_r23_two_loop_census"]')
t = t.replace('chk("B2 水位合計 = 243/243（四件套宣稱值）", (tot_pass, tot_all) == (243, 243),',
              'chk("B2 水位合計 = 250/250（四件套宣稱值）", (tot_pass, tot_all) == (250, 250),')
t = t.replace('not p.startswith(("82_", "83_",', 'not p.startswith(("81_", "82_", "83_",')
p.write_text(t)
print("audit updated")

p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §十五 R23 更新（2026-12-14；append-only）—— A6 第一階段：殘留清單化

```text
A6 MT2（2-loop）  🟡 → 🟡【進展，未閉】：由「黑洞（未定義）」降為「精確殘留清單」
   ① 完整列舉：φφ 4 張｜ψψ 10 張｜頂點 50 張（62？實為 64 張相異 2-loop 圖，L=2 全對）
   ② 費米流守恆（逐圖）；分類：可約（含雙線對）／不可約
   ③ 可約部分極點係數 = a·b = 1/3（精確；a=1/2、b=2/3 與 R18 一致）
   ④ ★ 不可約殘留 = 3 族 master integral：
        S_φφ（sunset 2ψ+1φ）｜S_ψψ（sunset 2φ+1ψ）｜S_vert（頂點 sunset）
   ⑤ 本輪【不發佈任何 2-loop 係數】（3 族 master 未算；承 R14 v1 先例）
⟹ A6 之剩餘 = 第二階段（3 個 master 之 1/ε 極點 → β_y^(2) 組裝）
⟹ 三支柱不受影響（皆係數無關）—— 本輪機核確認
```

### 殘留現況（R23 後）

```text
A6 🟡（唯一未閉；已有精確範圍與下一步）
其餘全部 ✅｜隱含條件 C①–C④（明示）｜他主題：B3（M50 側）
```
"""
p.write_text(t)
print("docs/24 updated")

p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §二十五 R23 輪（2026-12-14；append-only）— A6 第一階段：列舉與殘留

```text
scripts/22_r23_two_loop_census.py（7/7；run1 費米流計數錯，已凍結）

列舉：φφ 4｜ψψ 10｜頂點 50（64 張相異 2-loop 圖）
分類：含雙線對／不含（可約／不可約）
可約極點：a·b = 1/3（精確）
不可約：3 族 master（S_φφ、S_ψψ、S_vert）—— 未算
⟹ 不發佈任何 2-loop 係數（R14 v1 先例）
⟹ 三支柱不受影響
```

### 水位（R23 後）

```text
…R21 8＋R22 9＋R23 7 ＝ 250/250
```
"""
p.write_text(t)
print("ledger synced")

p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記十七（2026-12-14，R23；append-only）—— A6 第一階段

```text
scripts/22_r23_two_loop_census.py（7/7）

完整列舉 64 張相異 2-loop 圖（φφ 4｜ψψ 10｜頂點 50），L = I − V + 1 = 2 全對
分類：可約（含雙線對）／不可約
可約極點係數 = a·b = 1/3（精確；a=1/2、b=2/3 與 R18 一致）
★ 不可約殘留 = 3 族 master integral（S_φφ、S_ψψ、S_vert）—— 未算
⟹ 本輪不發佈任何 2-loop 係數（3 族 master 未算，承 R14 v1 先例）
⟹ 三支柱不受 2-loop 影響（係數無關）
```

### 水位

```text
250/250 PASS
```
"""
p.write_text(t)
print("final_result synced")

p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §二十七 R23：A6 第一階段（2026-12-14；append-only）

```text
64 張 2-loop 圖完整列舉；可約極點 = a·b = 1/3（精確）
不可約殘留 = 3 族 master（S_φφ、S_ψψ、S_vert）—— 未算 ⟹ 不發佈係數
三支柱不受影響
產物：scripts/22（7/7）｜docs/45｜docs/46｜水位 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §二十八 第十九階段（append-only；R23 = A6 第一階段）

```text
# 日期        輪  主題                        產物                              機核
23 2026-12-14 R23 2-loop 圖列舉與殘留           scripts/22｜docs/45,46｜data/22    7/7
```

### 一句

```text
64 張圖列清，可約極點算死（a·b = 1/3），不可約只剩 3 族 master —— 但係數未出，唔發佈。水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 243/243 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9）",
              "機核 250/250 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7）")
t = t.replace("docs/44_r22_result.md        R22 結果：★B6 收口 —— 射影自同構群平凡，四射線係譜論點",
              "docs/44_r22_result.md        R22 結果：★B6 收口 —— 射影自同構群平凡，四射線係譜論點\n"
              "docs/45_r23_prereg.md        R23 判據（★後驗；run1 凍結）\n"
              "docs/46_r23_result.md        R23 結果：A6 第一階段 —— 64 張 2-loop 圖列舉、3 族 master 殘留")
t = t.replace("scripts/01..21               二十輪主腳本（…R21 κ-無關、R22 射影作用）",
              "scripts/01..22               二十一輪主腳本（…R22 射影作用、R23 2-loop 列舉）")
p.write_text(t)
print("README synced")
