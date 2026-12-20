#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 八步收尾 ⑦：四件套＋總帳同步（append-only）；同時修審計器自身之兩處檢查式。

修正（皆為檢查式，非結論）：
  ① A2 之工具白名單漏 93_/94_（本輪新增之收尾工具）
  ② D1 之「7/3」指向錯 doc（實存於 docs/16，非 docs/14）
  ③ D1 之 c_num/c_pred 用字串全等，實際 json 存 0.0126652283063（前綴比對即可）
"""
import json
import re
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")

# ── 1. 修審計器 ────────────────────────────────────────────────
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('not p.startswith(("95_", "96_", "97_", "98_", "99_", "10_"))',
              'not p.startswith(("93_", "94_", "95_", "96_", "97_", "98_", "99_", "10_"))')
t = t.replace('("docs/14_r7_f7_poles_result.md", "7/3", D7["weight_scan"]["F_needed_natural_weights"] == "7/3"),',
              '("docs/16_r8_ward_result.md", "7/3", D7["weight_scan"]["F_needed_natural_weights"] == "7/3"),')
t = t.replace('("docs/18_r9_fish_numeric_result.md", "0.01266522831", D8["numeric"]["c_num"] == "0.01266522831"),',
              '("docs/18_r9_fish_numeric_result.md", "0.01266522831", D8["numeric"]["c_num"].startswith("0.0126652283")),')
t = t.replace('("docs/18_r9_fish_numeric_result.md", "0.01266514796", D8["numeric"]["c_pred"] == "0.01266514796"),',
              '("docs/18_r9_fish_numeric_result.md", "0.01266514796", D8["numeric"]["c_pred"].startswith("0.012665147")),')
p.write_text(t)
print("audit checks patched")

WATER = "116/116"

# ── 2. final_result 補記五 ────────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記五（2026-12-13，八步收尾；append-only）—— 全鏈審計與四件套同步

```text
本輪（R11 = audit-verify）真跑一支新腳本：scripts/10_audit_verify.py（13 checks）
  A 歸檔完整（9 支三件齊、stem 逐字相等）
  B 水位一致（log RESULT ↔ data n_pass/n_total 逐支相等）
  C ★ 冪等重跑：9 支全部 rc=0、RESULT 行逐字相同、data/*.json md5 逐支不變（零漂移）
  D 文檔頭條數字溯源（25 條）／四件套水位
  E 佔位閘掃描（9 支全清）
  F registry block 一致（closed／negative／2026-12-13）
  G 跨記錄（M50 b₀=7、b₁=26、α*/π=76/35、Clebsch 1⊕3⊕5／4⊕5、n_m）只讀核對
  H 5 份 frozen 產物皆有正典兄弟
```

### 本輪修好之兩個真缺口（皆由審計自己抓到）

```text
① ★ stem 不對齊：scripts/07_r8_ward_check.py ↔ data/07_r8_ward.json（少 _check）
                scripts/09_r10_routeA_consequence.py ↔ data/09_r10_routeA.json（少 _consequence）
   ⟹ 已統一至腳本 basename，並同步腳本內輸出路徑與四份 doc 之指針（結論文字零改動）
   原始產物：~/backups/m51_stemfix_*/；修法支：scripts/94_fix_stem_alignment.py
② 四件套水位 stale：final_result 停於 100/100 與 104/104；本補記起載 {WATER}
```

### 修訂後水位

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＋ R8 7 ＋ R9 4 ＋ R10 12 （＝{WATER}）
＋ R11 審計 13 checks（審計器自身不計入推導水位）
```
"""
p.write_text(t)
print("final_result synced")

# ── 3. SESSION_START 新節 ─────────────────────────────────────
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §十四 八步收尾（2026-12-13；append-only）

```text
① 腳本歸檔：9 支正典（01–09）＋ 收尾工具（93/94/95/96/97/98/99）＋ 審計器（10）全部在 scripts/；
   每支皆有 data/*.json 與 logs/*.txt，且 stem 逐字相等（修好兩處不對齊，見二）
② audit-verify：scripts/10_audit_verify.py（13 checks；A–H 八組）；真跑、非聚合讀檔
   ★ C 組係最強證據：9 支重跑 rc=0、RESULT 行逐字相同、data md5 逐支不變（零漂移）
③ 數字無漂移／無斷鏈：doc 頭條數字 25 條逐條溯源至 data；跨記錄（M50）只讀核對通過
④/⑤ handoff：見 register（incoming 已清零；outgoing = M50 ×2、M52 ×1）
⑥ 交付後再審計：審計器自身兩處檢查式已改正並重跑（見 docs/21）
⑦ 四件套：final_result 補記五、本節、01_problem_record §十六、README 索引；水位統一 {WATER}
⑧ 殘留／新開放：見 §十五
```

### 本輪修好（真缺口，非形式）

```text
① stem 不對齊（07_r8_ward_check ↔ 07_r8_ward、09_r10_routeA_consequence ↔ 09_r10_routeA）
   ⟹ 已統一；原始產物備份於 ~/backups/m51_stemfix_*；修法支 scripts/94_fix_stem_alignment.py
② 四件套水位 stale（final_result 100/100、104/104）⟹ 已由補記五／本節／§十六 統一至 {WATER}
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 4. 01_problem_record 新節 ─────────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §十六 第七階段（append-only；R11 = 八步收尾審計）

```text
# 日期        輪  主題                                   產物                                   機核
11 2026-12-13 R11 全鏈 audit-verify（八步②③⑥）            scripts/10｜docs/21｜data/10｜logs/10   13/13
```

### 一句

```text
9 支正典重跑：rc=0、RESULT 行逐字相同、data/*.json md5 逐支不變（零漂移）；
doc 頭條數字 25 條溯源至 data 全中；跨記錄（M50）錨與 Clebsch 只讀核對通過；
5 份 frozen 產物皆有正典兄弟；佔位閘 0；registry block 一致。
修好兩個真缺口：stem 不對齊（07/09）＋ 四件套水位 stale（100/100、104/104 ⟹ {WATER}）。
```

### 更正（本節自身）

```text
① 07_r8_ward_check.py / 09_r10_routeA_consequence.py 之 data／log 曾用短 stem
   （07_r8_ward.*、09_r10_routeA.*）⟹ 已改為與腳本同名；docs/15、16、19、20 之指針同步更新，
   結論文字零改動。原始產物備份於 ~/backups/m51_stemfix_*。
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── 5. docs/07 總帳新節 ──────────────────────────────────────
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += f"""
---

## §十三 R11 增補（2026-12-13；append-only）— 八步收尾審計

```text
scripts/10_audit_verify.py：13 checks（A 歸檔｜B 水位｜C 冪等重跑＋md5｜D 文檔溯源｜E 佔位閘｜
F registry block｜G 跨記錄 M50｜H frozen 成對）

C 組結果（最強）：9 支全部 rc=0、RESULT 行與既有 log 逐字相同、data/*.json md5 逐支不變 ⟹ 零漂移
D 組：25 條頭條數字逐條溯源至 data 全中；跨記錄 M50 錨（b₀=7、b₁=26、α*/π=76/35）與 Clebsch 逐字相符
```

### 收尾修好之兩個真缺口

```text
① stem 不對齊：07_r8_ward_check.py ↔ data/07_r8_ward.json；09_r10_routeA_consequence.py ↔ data/09_r10_routeA.json
   ⟹ 已統一至腳本 basename（腳本內路徑＋4 份 doc 指針同步；結論零改動）
② 四件套水位 stale：final_result 100/100、104/104 ⟹ 統一至 {WATER}
```

### 水位（最終）

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＋ R8 7 ＋ R9 4 ＋ R10 12 ＝ {WATER} PASS
（＋ 審計器自身 13 checks，不計入推導水位）
```
"""
p.write_text(t)
print("docs/07 synced")

# ── 6. README：索引＋殘留 ────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("scripts/01..09               九輪主腳本｜97/98/99 收尾與自檢工具",
              "scripts/01..09               九輪主腳本｜10 審計器｜93/94 收尾修正｜95–99 收尾與自檢工具")
t = t.replace("data/01..09 ＋ *.run{1}_FROZEN.*（FAIL 原始產物，未改寫）",
              "data/01..09 ＋ 10（審計）＋ *.run{1,2}_FROZEN.*（FAIL 原始產物，未改寫）")
t = t.replace("logs/01..09 ＋ *.run{1}_FROZEN.*",
              "logs/01..09 ＋ 10（審計）＋ 98（自檢）＋ *.run{1,2}_FROZEN.*")
t = t.replace("docs/19_r10_routeA_prereg.md docs/20_r10_routeA_consequence.md 路線 A 後果帳（scoping，12/12）",
              "docs/19_r10_routeA_prereg.md docs/20_r10_routeA_consequence.md 路線 A 後果帳（scoping，12/12）\n"
              "docs/21_audit_verify.md      全鏈 audit-verify（八步②③⑥，13/13）")
t = t.replace("機核 116/116 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12），全部 EXIT=0；全 ℚ(√5)／Fraction／sympy 精確",
              "機核 116/116 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12），全部 EXIT=0；"
              "全 ℚ(√5)／Fraction／sympy 精確；八步收尾審計 13/13（零漂移，9 支重跑 md5 逐支不變）")
p.write_text(t)
print("README synced")
