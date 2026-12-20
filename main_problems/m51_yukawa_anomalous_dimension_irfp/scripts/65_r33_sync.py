#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R33 收尾：更正鏈（docs/55、36）、docs/24（A7→A7b）、docs/62 指針、四件套、台帳、README、清冊、CANON。"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8") as fh:
        fh.write(s)


# ── 1. docs/55（R28 result）§更正三 ───────────────────────────
p = os.path.join(ROOT, "docs", "55_r28_result.md")
wr(p, rd(p) + """
---

## §更正三（R33，2026-12-19；append-only）—— c 由 0 更正為 2

```text
本檔原文：c = 0（「三角圖 UV 次數 4 − 2·3 = −2 < 0 ⟹ UV 有限」）
更正（scripts/31，9/9；文獻雙錨）：c = 2
  根因：表面冪次忽略了每個費米子傳播子之 Dirac 分子 k̸（各令冪次 +1）
        ⟹ 有效冪次 = 4 − 3·2 + 2 = 0 ⟹ 對數發散（非有限）
  機核：頂點 UV 極點 = 2/ε·y³/(16π²) ⟹ c = 2
  錨定：以 c = 2 代入 (N,n_s) = (1,1) ⟹ β₁ = 2a + b + c = 1 + 2 + 2 = 5
        ＝ 文獻 [UT Austin eq.143；Darmstadt eq.55] 之實純量 Yukawa 值 5 ✓
⟹ 導正式：β₁ = N + 2N·n_s + 2（見 docs/64 §四）
⟹ 判詞不變：錨值 5 = 一無色 Dirac ＋ 一實純量，仍非 IDCM 夸克內容（N=3 ⟹ 17 或 29）
```
""")
print("docs/55 §更正三")

# ── 2. docs/36（R18 result）§更正四（b、c 之最終狀態）──────────
p = os.path.join(ROOT, "docs", "36_r18_result.md")
wr(p, rd(p) + """
---

## §更正四（R33，2026-12-19；append-only）—— c 之最終值

```text
§更正（R28）記：c = 0（三角圖 UV 有限）
§更正四（R33）：c = 2 —— 三角圖實為對數發散（有效冪次 0，非 −2）；見 docs/55 §更正三、docs/64
最終：a = N/2｜b = 2N·n_s｜c = 2 ⟹ β₁ = N + 2N·n_s + 2
         (1,1) = 5（＝文獻錨）｜(3,2) = 17｜(3,4) = 29｜(3,5) = 35
```
""")
print("docs/36 §更正四")

# ── 3. docs/24：A7 → 部分結案；新增 A7b ────────────────────────
p = os.path.join(ROOT, "docs", "24_residual_open_problems.md")
wr(p, rd(p) + """
---

## §二十七 R33 更新（2026-12-19；append-only）—— A7 部分結案、新增 A7b

```text
【A7 部分結案】M50 之 SM 極限挑戰【成立】：
  缺陷定位 = R28 之 c = 0（三角圖判成 UV 有限係錯：表面冪次忽略 Dirac 分子）
  機核：頂點極點 2/ε·y³/(16π²) ⟹ c = 2；以 (1,1) 復現文獻值 5 ✓
  導正：β₁ = N + 2N·n_s + 2
【A7b 🟡 新】絕對色因子之帳未清：c = 2 係「單費米圈、無色」；
  含色時頂點修正 ∝ C_F（SU(3)：4/3）抑或 ∝ N_c 須另算（R19 之舊色分析已撤回，不可引用）
【錨值 5】新身份 = 一無色 Dirac ＋ 一實純量（1,1）；IDCM 夸克（3,2)/(3,4) ⟹ 17/29；
  M52 之 (3,5) ⟹ 35 ⟹ 三線皆不到 5 ⟹ 錨值識別仍死（理由比 R28 更硬）
【狀態】A1–A5 ✅｜A6 🟡｜A7 ✅（部分結案）｜A7b 🟡 新｜B2 🟡｜R19 🟡 撤回
【禁則】M1–M8；另記 R33 run1 之 sum() 崩為第三次同型（R19／R28）
```
""")
print("docs/24 §二十七")

# ── 4. docs/62 指針（R32 說 A7 open）───────────────────────────
p = os.path.join(ROOT, "docs", "62_r32_closeout.md")
wr(p, rd(p) + """
---

## §六 後記（R33，2026-12-19；append-only）

```text
本檔 §四 記「A7 🟡★ 新（SM 極限校準）」⟹ R33 已部分結案：M50 之診斷成立，
缺陷 = R28 之 c = 0（三角圖實為對數發散），更正 c = 2，並以 (1,1) 復現文獻 5。
新殘留 A7b = 絕對色因子 C_F 之帳。詳 docs/63、docs/64、docs/24 §二十七。
```
""")
print("docs/62 §六 後記")

# ── 5. 水位現算 ──────────────────────────────────────────────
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

# ── 6. 四件套 ────────────────────────────────────────────────
BLK = """
---

## §{h} R33（2026-12-19；append-only）—— M50 之挑戰成立：c 由 0 → 2

```text
M50 指「SM 極限未過 ⟹ 錨值 5 之識別不成立」⟹ 本輪裁決：其診斷【成立】。
缺陷定位：R28 之 c = 0 —— 頂點三角圖被判 UV 有限係錯（表面冪次 4−2·3 = −2 忽略兩個 Dirac 分子）
  機核：頂點極點 2/ε·y³/(16π²) ⟹ c = 2；文獻雙錨（UT eq.143、Darmstadt eq.22）
  錨定：(N,n_s) = (1,1) ⟹ β₁ = 1 + 2 + 2 = 5 ＝ 文獻值 ✓
導正式：β₁ = N + 2N·n_s + 2 ⟹ (1,1)=5｜(3,2)=17｜(3,4)=29｜(3,5)=35
⟹ 錨值 5 之新身份 = 一無色 Dirac ＋ 一實純量；仍非 IDCM 夸克內容 ⟹ 識別仍死
殘留：A7 部分結案；新增 A7b（絕對色因子 C_F 之帳）
產物：scripts/31（9/9）｜docs/63、64｜水位 {W}
```
"""
for fn, h in [("SESSION_START.md", "三十七"), ("01_problem_record.md", "三十八")]:
    p = os.path.join(ROOT, fn)
    wr(p, rd(p) + BLK.format(h=h, W=W))
    print(fn, "->", h)

p = os.path.join(ROOT, "final_result.md")
wr(p, rd(p) + """
---

## ★ 補記二十五（2026-12-19，R33；append-only）—— c = 0 係錯

```text
M50 之 SM 極限挑戰成立。缺陷 = R28 之 c = 0（頂點三角圖實為對數發散：有效冪次 0）。
機核 c = 2；以 (1,1) 復現文獻 5（UT eq.143／Darmstadt eq.22）。
導正：β₁ = N + 2N·n_s + 2 ⟹ (3,2)=17、(3,4)=29、(3,5)=35 ⟹ 錨值 5 仍死（=一無色 Dirac＋一實純量）。
新殘留 A7b：絕對色因子 C_F 之帳。水位 %s。
```
""" % W)
print("final_result 補記二十五")

# ── 7. 台帳 ──────────────────────────────────────────────────
p = os.path.join(ROOT, "docs", "07_synthesis_ledger.md")
wr(p, rd(p) + """
---

## §三十四 R33 輪（2026-12-19；append-only）—— SM 極限校準

```text
scripts/31_r33_sm_limit.py（9/9；run1 sum() 崩凍結）

文獻雙錨：實純量 Yukawa 之 y³ 係數 = 5（UT eq.143 全制；Darmstadt eq.22 半制 5/2）
★ 診斷：R28 之 c = 0 錯 —— 表面冪次 4−2·3 = −2 忽略 Dirac 分子 ⟹ 有效 0 ⟹ 對數發散
機核：頂點極點 = 2/ε·y³/(16π²) ⟹ c = 2；(1,1) ⟹ 1+2+2 = 5 = 文獻 ✓
導正：β₁ = N + 2N·n_s + 2；(3,2)=17｜(3,4)=29｜(3,5)=35 ⟹ 錨值 5 仍死
A7 部分結案；A7b（C_F 之帳）新開
```

### 水位（R33 後）

```text
""" + "…R32 6＋R33 9 ＝ %s" % W + """
```
""")
print("ledger §三十四")

# ── 8. README：docs 63/64、scripts 31、水位 ────────────────────
p = os.path.join(ROOT, "README.md")
t = rd(p)
t = t.replace("docs/62_r32_closeout.md      R32 八步收尾報告（①–⑧ 逐項；A7 新開放問題）",
              "docs/62_r32_closeout.md      R32 八步收尾報告（①–⑧ 逐項；A7 新開放問題）\n"
              "docs/63_r33_prereg.md        R33 判據（★後驗；run1 凍結）\n"
              "docs/64_r33_result.md        R33 結果：★c = 0 係錯（頂點三角圖對數發散）⟹ c = 2；文獻錨 5")
if "scripts/31_r33_sm_limit.py" not in t:
    t = t.replace("scripts/29_number_provenance_scan.py  R32 嚴格局域掃描（雙向前綴＋量級感知）",
                  "scripts/31_r33_sm_limit.py   R33 SM 極限校準（頂點三角圖極點；文獻錨）\n"
                  "scripts/29_number_provenance_scan.py  R32 嚴格局域掃描（雙向前綴＋量級感知）")
t = t.replace("R30 4、R31 5、R32 6）", "R30 4、R31 5、R32 6、R33 9）")
import re
t = re.sub(r"機核 \d+/\d+ PASS（", "機核 %s PASS（" % W, t, count=1)
wr(p, t)
print("README updated")

# ── 9. 清冊：31 入正典表 ─────────────────────────────────────
p = os.path.join(ROOT, "docs", "61_scripts_manifest.md")
t = rd(p)
t = t.replace("| 正典（L1） | `01`–`29`（跳 `10`） | 28 |",
              "| 正典（L1） | `01`–`31`（跳 `10`、`30`） | 29 |")
t = t.replace("合計 `scripts/*.py` ＝ **55** 支（28 ＋ 1 ＋ 26）。",
              "合計 `scripts/*.py` ＝ **56** 支（29 ＋ 1 ＋ 26）。")
t = t.replace("| `29_number_provenance_scan` | R32 | ✓ | ✓ | 本檔 §五 |",
              "| `29_number_provenance_scan` | R32 | ✓ | ✓ | 本檔 §五 |\n"
              "| `31_r33_sm_limit` | R33 | ✓ | ✓ | docs/63–64 |")
wr(p, t)
print("manifest: +31")

# ── 10. CANON +31 ───────────────────────────────────────────
p = os.path.join(ROOT, "scripts", "10_audit_verify.py")
t = rd(p)
t = t.replace('"29_number_provenance_scan"]', '"29_number_provenance_scan", "31_r33_sm_limit"]')
wr(p, t)
print("CANON +31_r33_sm_limit")
