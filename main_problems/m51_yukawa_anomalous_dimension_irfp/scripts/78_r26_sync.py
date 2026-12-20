#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R26 收尾同步。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "262/262"

p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"22_r23_two_loop_census", "23_r24_masters"]',
              '"22_r23_two_loop_census", "23_r24_masters", "24_r26_master_numeric"]')
t = t.replace('chk("B2 水位合計 = 255/255（四件套宣稱值）", (tot_pass, tot_all) == (255, 255),',
              'chk("B2 水位合計 = 262/262（四件套宣稱值）", (tot_pass, tot_all) == (262, 262),')
t = t.replace('not p.startswith(("79_", "80_",', 'not p.startswith(("77_", "78_", "79_", "80_",')
p.write_text(t)
print("audit updated")

# docs/48 §更正（append-only）
p = ROOT / "docs" / "48_r24_result.md"
t = p.read_text()
t += """
---

## §更正（R26，2026-12-19；append-only）—— 「未獨立核」撤銷

```text
原文（本檔 §一③）：直接數值 quadrature 與手推 IBP 兩路獨立核【皆未過】⟹ 標「推導級，未獨立核」
更正：該失敗係【核對程式本身之錯】，非封閉式之錯 ——
   R24 之 Feynman 參數積分式誤寫 z·x·y = (1−s)·s·τ（實為 (1−s)·s²·τ），
   ⟹ s 之指數誤為 1−D/2（實為 D/2−2）⟹ 積分被系統性高估，D→4 時達 7 個量級。
R26（scripts/24，7/7）：修正後 MC（4 個 D）＋ Gauss–Legendre（1 點）兩路獨立求值，
   全在 1 ± 0.02 內；GL 之 ratio = 1.000000。
⟹ 封閉式【已獨立核】；本檔之「推導級」標記【撤銷】。
```

### 仍成立之部分

```text
§五「為何唔發佈 β^(2)」仍成立 —— 組裝（腿相減 + β = 2a₁ 之 2-loop 版）未做、未校準。
```
"""
p.write_text(t)
print("docs/48 correction appended")

# docs/24 §十八
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §十八 R26 更新（2026-12-19；append-only）—— master 已獨立核；新禁則 M3

```text
A6 MT2  🟡 → 🟡（僅餘組裝）：
   ✅ ① 3 族 master 解析式：已推導（R24）＋ 已獨立核（R26：MC 4 點 + GL 1 點，ratio 1.000）
   ⏳ ② 組裝：2-loop 版「腿相減 + β = 2a₁」＋ 校準閘 —— 唯一剩餘
   ⟹ 唔再有未核輸入擋路；β^(2) 仍未得

★ R24「未獨立核」之原因查明 = 核對程式之錯（Feynman 參數式漏 s² 之 s ⟹ s 指數誤 1−D/2）
   ⟹ docs/48 §更正（撤銷該標記）

★ 新禁則 M3（本記錄第三條方法論禁則）：
   凡「數值核失敗」且差達數量級者，必先驗【核對程式本身】——
   若核對程式與被核對象同人同輪撰寫，失敗時應先懷疑核對程式。
   （M1：禁字串級檢查｜M2：禁無量綱距離判準｜M3：禁未核之核對程式）
```

### 殘留現況（R26 後）

```text
A6 🟡（僅餘組裝步驟）｜B2 🟡（上游：表象空間）｜其餘全部 ✅
```
"""
p.write_text(t)
print("docs/24 updated")

# ledger
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §二十七 R26 輪（2026-12-19；append-only）— master 之獨立數值驗證

```text
scripts/24_r26_master_numeric.py（7/7）

★ 定位 R24 失敗之因：核對程式漏 s² 之 s ⟹ zxy = (1−s)s²τ（非 (1−s)sτ）
   ⟹ s 指數 D/2−2（非 1−D/2）⟹ 積分高估（D→4 達 7 個量級）
修正後兩路求值：MC(4 個 D) ratio 1.0005/0.9994/0.9927/0.9861；GL(3.60) ratio 1.000000
⟹ 封閉式已獨立核；R24「推導級」撤銷；A6 僅餘組裝
⟹ 新禁則 M3
```

### 水位（R26 後）

```text
…R24 5＋R26 7 ＝ 262/262
```
"""
p.write_text(t)
print("ledger synced")

p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記十九（2026-12-19，R26；append-only）—— 可以求值：master 已獨立核

```text
scripts/24_r26_master_numeric.py（7/7）

★ R24 數值核失敗之因 = 核對程式錯：z·x·y = (1−s)s²τ（漏 s² 之 s）⟹ s 指數 D/2−2（非 1−D/2）
修正後：MC(D=3.90/3.60/3.20/3.05) ratio = 1.0005/0.9994/0.9927/0.9861
        GL(D=3.60) ratio = 1.000000
⟹ I(ν) = (4π)^{{−D}}(p²)^{{D−Σν}}ΠΓ(D/2−ν_i)Γ(Σν−D)/[ΠΓ(ν_i)Γ(3D/2−Σν)] 【已獨立核】
⟹ R24「推導級，未獨立核」撤銷（docs/48 §更正）
⟹ A6 僅餘【組裝】：2-loop 版腿相減 + β = 2a₁ 校準閘
⟹ 新禁則 M3：數值核失敗達數量級者，必先驗核對程式本身
```

### 水位

```text
262/262 PASS
```
"""
p.write_text(t)
print("final_result synced")

p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §三十 R26：master 已獨立核（2026-12-19；append-only）

```text
R24 失敗之因 = 核對程式漏 s² 之 s ⟹ s 指數 D/2−2（非 1−D/2）
兩路求值：MC 4 點（ratio 0.986–1.001）＋ GL 1 點（1.000000）⟹ 封閉式已獨立核
A6 僅餘組裝一步；新禁則 M3
產物：scripts/24（7/7）｜docs/50｜docs/51｜docs/48 §更正｜水位 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §三十一 第二十二階段（append-only；R26 = master 獨立核）

```text
# 日期        輪  主題                          產物                              機核
26 2026-12-19 R26 master 封閉式獨立數值驗證      scripts/24｜docs/50,51｜data/24    7/7
```

### 一句

```text
可以求值：MC 同 GL 兩路都對上，GL 係 1.000000 —— 之前七個量級嘅差，係我核對程式漏咗一個 s。
水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 255/255 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5）",
              "機核 262/262 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7）")
t = t.replace("docs/48_r24_result.md        R24 結果：A6 第二階段 —— master 解析式（推導級，未獨立核）",
              "docs/48_r24_result.md        R24 結果：A6 第二階段 —— master 解析式（§更正 R26：已獨立核）\n"
              "docs/49_r25_register_return.md  R25：Register 發還處置（M53 XC3）\n"
              "docs/50_r26_prereg.md        R26 判據（★後驗）\n"
              "docs/51_r26_result.md        R26 結果：★master 封閉式已獨立核（MC＋GL 兩路）")
t = t.replace("scripts/01..23               二十二輪主腳本（…R23 2-loop 列舉、R24 master 解析式）",
              "scripts/01..24               二十三輪主腳本（…R24 master 解析式、R26 數值驗證）")
p.write_text(t)
print("README synced")
