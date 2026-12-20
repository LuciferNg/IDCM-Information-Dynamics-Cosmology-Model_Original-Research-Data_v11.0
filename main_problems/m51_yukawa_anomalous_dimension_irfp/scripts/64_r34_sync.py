#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R34 收尾：更正鏈、docs/24、四件套、台帳、README、清冊、CANON、水位。"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8") as fh:
        fh.write(s)


# ── 1. docs/55 §更正四（a 之 N → n_f）───────────────────────
p = os.path.join(ROOT, "docs", "55_r28_result.md")
wr(p, rd(p) + """
---

## §更正四（R34，2026-12-19；append-only）—— a 之「N」須拆為 n_f 與 N_c

```text
§更正三（R33）記：β₁ = N + 2N·n_s + 2，N = 含色 Dirac
更正四（R34，scripts/32，11/11）：
  顯式色收縮 ⟹ 三張圖之 N_c 依賴【不同】：
    純量自能（閉合色圈）  Σ_a δ_aa = N_c      ⟹ b = 2·N_c·n_s
    費米自能（開線）      δ_ii = 1（無色）    ⟹ 2a = n_f
    頂點三角圖            δ_ia δ_ab δ_bj = δ_ij ⟹ c = 2（無色，非 C_F）
  ⟹ 最終：β₁ = n_f + 2·N_c·n_s + 2（頂點=y 制）；SM 制取其半
  ⟹ SM 雙錨：輕子 (1,1,1) ⟹ 5 ⟹ 5/2 ✓｜夸克 (1,3,1) ⟹ 9 ⟹ 9/2 ✓（同一 2 倍換算）
```
""")
print("docs/55 §更正四")

# ── 2. docs/64（R33 result）§更正 ───────────────────────────
p = os.path.join(ROOT, "docs", "64_r33_result.md")
wr(p, rd(p) + """
---

## §更正（R34，2026-12-19；append-only）—— §四 之表以「N＝含色 Dirac」寫，數值須改

```text
原文 §四：β₁ = N + 2N·n_s + 2，表中 (3,2) = 17、(3,4) = 29、(3,5) = 35
更正（scripts/32，顯式色收縮）：費米自能【無色因子】⟹ 2a = n_f（味數），非 N_c
  ⟹ β₁ = n_f + 2·N_c·n_s + 2
  ⟹ 夸克 sector（n_f = 1，M50：每頂點一代）：
        (n_f,N_c,n_s) = (1,3,1) = 9｜(1,3,2) = 15｜(1,3,4) = 27｜(1,3,5) = 33
  舊表 (3,·) 之值皆高出 2（把 n_f 誤用成 N_c）。
★ 錨值 5 之判【不變且更強】：無色唯一解 (1,1,1) = 5；有色最小值 = 9 > 5 ⟹ 結構 no-go。
★ 另：SM 極限由 R33 之「未通過」轉為【通過】（輕子 5/2、夸克 9/2，同一 2 倍換算）。
```
""")
print("docs/64 §更正")

# ── 3. docs/24 §二十八 ─────────────────────────────────────
p = os.path.join(ROOT, "docs", "24_residual_open_problems.md")
wr(p, rd(p) + """
---

## §二十八 R34（2026-12-19；append-only）—— A7b 結案、SM 極限通過、錨值 5 升為結構 no-go

```text
【A7b ✅ 結案】顯式色收縮（scripts/32，11/11）：
    b ∝ N_c（閉合色圈）｜a ∝ n_f（開線，無色）｜c ∝ 1（δ_ij，非 C_F）
    ⟹ β₁ = n_f + 2·N_c·n_s + 2（頂點=y 制）；SM 制 = 半
【SM 極限 ✅ 通過】輕子 (1,1,1) ⟹ 5/2 ＝ 3/2 + 1；夸克 (1,3,1) ⟹ 9/2 ＝ 3/2 + 3
    同一 2 倍換算同時命中兩 sector ⟹ 非巧合（M50 之「3/2」係部分項，非總值）
【錨值 5】解集唯一 (1,1,1)＝一無色 Dirac ＋ 一實純量；有色最小值 9
    ⟹ 對 IDCM 夸克 sector 為【不可能】（no-go），非「未達」
【狀態】A1–A5 ✅｜A6 🟡（C_{2,1} 未算）｜A7 ✅｜A7b ✅｜B2 🟡（上游）｜R19 🟡 撤回
【保留解除】「β₁ 絕對值不可用於夸克 sector」之保留解除 —— 可用，值 9（SM 制 9/2）
【水位】314/314（30 支正典）
```
""")
print("docs/24 §二十八")

# ── 4. 水位 ────────────────────────────────────────────────
tot = tol = 0
for f in sorted(os.listdir(os.path.join(ROOT, "data"))):
    if not f.endswith(".json") or "FROZEN" in f or not f[:2].isdigit() or f.startswith("10_"):
        continue
    d = json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
    if "n_pass" in d:
        tot += d["n_pass"]
        tol += d["n_total"]
W = "%d/%d" % (tot, tol)
print("live water:", W)

# ── 5. 四件套 ──────────────────────────────────────────────
BLK = """
---

## §{h} R34（2026-12-19；append-only）—— SM 極限通過；A7b 結案；錨值 5 升為 no-go

```text
色帳（scripts/32，11/11）：b ∝ N_c｜a ∝ n_f（非 N_c）｜c ∝ 1（非 C_F）
  ⟹ β₁ = n_f + 2·N_c·n_s + 2（頂點=y 制）；SM 制取其半
SM 雙錨 ✅：輕子 5/2（＝3/2+1）｜夸克 9/2（＝3/2+3）——同一 2 倍換算命中兩個 sector
錨值 5：唯一解 (n_f,N_c,n_s) = (1,1,1)（無色 Dirac ＋ 實純量）；有色最小值 9
  ⟹ 對夸克 sector 為【結構 no-go】，非數值未達；錨值識別死，理由最終化
殘留：A6 🟡（C_{2,1}）｜B2 🟡（上游）｜其餘 ✅；「絕對值不可用」之保留解除
產物：scripts/32｜docs/65、66｜水位 {W}
```
"""
for fn, h in [("SESSION_START.md", "三十八"), ("01_problem_record.md", "三十九")]:
    p = os.path.join(ROOT, fn)
    wr(p, rd(p) + BLK.format(h=h, W=W))
    print(fn, "->", h)

p = os.path.join(ROOT, "final_result.md")
wr(p, rd(p) + """
---

## ★ 補記二十六（2026-12-19，R34；append-only）—— SM 極限通過

```text
顯式色收縮：b ∝ N_c、a ∝ n_f、c ∝ 1 ⟹ β₁ = n_f + 2·N_c·n_s + 2（SM 制半）
SM 雙錨：輕子 5/2、夸克 9/2（同一 2 倍換算）✓✓
錨值 5 = (1,1,1) 唯一解；有色最小 9 ⟹ 對夸克 sector 為結構 no-go。
A7、A7b 皆結案；「β₁ 絕對值不可用於夸克 sector」之保留解除。水位 %s。
```
""" % W)
print("final_result 補記二十六")

# ── 6. 台帳 ────────────────────────────────────────────────
p = os.path.join(ROOT, "docs", "07_synthesis_ledger.md")
wr(p, rd(p) + """
---

## §三十五 R34 輪（2026-12-19；append-only）—— 色帳與 SM 雙錨

```text
scripts/32_r34_colour_bookkeeping.py（11/11）

色因子：純量自能 Σ_a δ_aa = N_c｜費米自能 δ_ii = 1｜頂點 δ_ia δ_ab δ_bj = δ_ij = 1
⟹ β₁ = n_f + 2 N_c n_s + 2（頂點=y 制）
SM 錨：輕子 5/2（3/2 + 1）｜夸克 9/2（3/2 + 3）—— 同一個 2 倍換算 ⟹ 雙 sector 同時命中
錨值 5：解集 {(1,1,1)}；有色最小值 9 ⟹ 夸克 sector 之結構 no-go
A7b 結案；保留解除；水位 """ + W + """
```
""")
print("ledger §三十五")

# ── 7. README ──────────────────────────────────────────────
p = os.path.join(ROOT, "README.md")
t = rd(p)
t = t.replace("docs/64_r33_result.md        R33 結果：★c = 0 係錯（頂點三角圖對數發散）⟹ c = 2；文獻錨 5",
              "docs/64_r33_result.md        R33 結果：★c = 0 係錯（頂點三角圖對數發散）⟹ c = 2；文獻錨 5\n"
              "docs/65_r34_prereg.md        R34 判據（★後驗；色帳與 SM 雙錨）\n"
              "docs/66_r34_result.md        R34 結果：★色帳 b∝N_c／a∝n_f／c∝1；SM 雙錨 5/2、9/2 通過；錨值 5 = no-go")
if "scripts/32_r34_colour_bookkeeping.py" not in t:
    t = t.replace("scripts/31_r33_sm_limit.py   R33 SM 極限校準（頂點三角圖極點；文獻錨）",
                  "scripts/32_r34_colour_bookkeeping.py  R34 色帳（三圖色收縮）＋SM 雙錨\n"
                  "scripts/31_r33_sm_limit.py   R33 SM 極限校準（頂點三角圖極點；文獻錨）")
t = t.replace("R32 6、R33 9）", "R32 6、R33 9、R34 11）")
t = re.sub(r"機核 \d+/\d+ PASS（", "機核 %s PASS（" % W, t, count=1)
t = t.replace("scripts/3[0-9]_*.py); do", "scripts/3[0-9]_*.py); do")
wr(p, t)
print("README updated")

# ── 8. 清冊 ────────────────────────────────────────────────
p = os.path.join(ROOT, "docs", "61_scripts_manifest.md")
t = rd(p)
t = t.replace("| 正典（L1） | `01`–`31`（跳 `10`、`30`） | 29 |",
              "| 正典（L1） | `01`–`32`（跳 `10`、`30`） | 30 |")
t = t.replace("合計 `scripts/*.py` ＝ **56** 支（29 ＋ 1 ＋ 26）。",
              "合計 `scripts/*.py` ＝ **57** 支（30 ＋ 1 ＋ 26）。")
t = t.replace("| `31_r33_sm_limit` | R33 | ✓ | ✓ | docs/63–64 |",
              "| `31_r33_sm_limit` | R33 | ✓ | ✓ | docs/63–64 |\n"
              "| `32_r34_colour_bookkeeping` | R34 | ✓ | ✓ | docs/65–66 |")
wr(p, t)
print("manifest +32")

# ── 9. CANON ───────────────────────────────────────────────
p = os.path.join(ROOT, "scripts", "10_audit_verify.py")
t = rd(p)
t = t.replace('"31_r33_sm_limit"]', '"31_r33_sm_limit", "32_r34_colour_bookkeeping"]')
wr(p, t)
print("CANON +32")
