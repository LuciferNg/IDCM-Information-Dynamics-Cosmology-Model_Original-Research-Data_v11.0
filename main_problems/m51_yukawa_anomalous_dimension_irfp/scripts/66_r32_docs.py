#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R32 收尾：四件套＋台帳＋殘留 之 R32 節（append-only；水位現算）。"""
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


tot = tol = 0
for f in sorted(os.listdir(os.path.join(ROOT, "data"))):
    if not f.endswith(".json") or "FROZEN" in f or not f[:2].isdigit() or f.startswith("10_"):
        continue
    d = json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
    if "n_pass" in d:
        tot += d["n_pass"]
        tol += d["n_total"]
W = "%d/%d" % (tot, tol)

R32 = """
## {h} R32（2026-12-19；append-only）—— 八步收尾②③⑦

```text
① 腳本歸檔：8 支探針入 scripts/oneoff/probes_m51/；新增 docs/61 清冊（含探針→正典支對照）
② 審計升級（E1 → AST 級假綠普查、B2 → 水位現算不寫死、D2 去「116」殘留、加 A1f–A1i 四閘）：
   抓出並修正兩支真佔位閘 —— 14（Z2.a chk(...,True)）、15（Z5.b chk(...,True)）；
   E1 舊版以 regex `chk\\(\\s*[^,]*,True,` 檢查，對「%-格式化之閘名」失效 ⟹ 假綠，已改 AST。
③ ★ 真漂移（新閘抓出）：docs/42 §一 ③ 寫「最佳離散 = 2.98×10¹³ GeV²」——
   真值 = 2.98×10⁴ GeV²（data/20 best_spread = 298043637171433/10000000000）；
   指數筆誤，已傳播至 docs/07、docs/24。判詞不變（離散 ≫ 容差）。
   另新增嚴格局域掃描 scripts/29（雙向前綴 ＋ 量級感知）：138 個 4+ 位小數斷言，
   命中 136、白名單 2（上游 M40 之 8.9773／7.9773 bit）、孤兒 0；46 個 ×10ⁿ／% 形態量級全部相符。
④⑤ register：入向掃描兩次（見下節）
⑦ 四件套水位現算 ＝ {W}（28 支正典）
```

### 本輪新禁則（並入 M 系列）

```text
M6  審計掃描器必須排除【自身日誌】：腳本一邊被 `> logs/NN.txt` 重定向、
    一邊掃 logs/*.txt 作數值池 ⟹ 池隨時間變（兩次跑出 6/6 vs 5/6）；
    更甚者上一輪 FAIL 訊息內之失配值會被回收成池成員（回聲池 ⟹ 失配歸零假綠）。
M7  「尾數前綴命中」不足以證明量級：doc 寫 2.98×10¹³、池存 2.98×10⁴ 時，
    尾數 2.98 相同 ⟹ 須另設【量級感知核】（容差 = 寫出位數之半單位）。
```

### 水位

```text
{W}（28 支正典；29 支納入，10 審計器不計）
```
"""

for fn, h in [("docs/24_residual_open_problems.md", "§二十五"),
              ("docs/07_synthesis_ledger.md", "§三十三")]:
    p = os.path.join(ROOT, fn)
    wr(p, rd(p) + R32.format(h=h, W=W))
    print(fn, "->", h)

FOUR = """
---

## §{h} R32 收尾（2026-12-19；append-only）

```text
八步②③⑦ 本輪：審計升級（E1→AST、B2→現算、+A1f–A1i）⟹ 抓出兩支真佔位閘（14/15）與一個真漂移
（docs/42 之 2.98×10¹³ 應為 2.98×10⁴ GeV²，已傳播 docs/07、docs/24）。
新增 scripts/29 嚴格局域掃描（雙向前綴＋量級感知）：138 斷言、孤兒 0、量級 46/46。
8 支探針入 scripts/oneoff/probes_m51/；新增 docs/61 清冊。
水位 {W}（28 支正典；現算，不寫死）。新禁則 M6（掃描器排除自身日誌）、M7（量級感知核）。
```
"""

for fn, h in [("SESSION_START.md", "三十六"), ("01_problem_record.md", "三十七")]:
    p = os.path.join(ROOT, fn)
    wr(p, rd(p) + FOUR.format(h=h, W=W))
    print(fn, "-> §", h)

p = os.path.join(ROOT, "final_result.md")
wr(p, rd(p) + """
---

## ★ 補記二十四（2026-12-19，R32 八步收尾；append-only）

```text
① 腳本歸檔：8 支探針 → scripts/oneoff/probes_m51/；docs/61 清冊
② 審計升級：E1 改 AST（舊 regex 對「%-格式化閘名」失效 ⟹ 假綠）⟹ 抓出 14 Z2.a、15 Z5.b 兩個真佔位閘；
   B2 改現算（不再寫死 288）；D2 去掉「116/116」殘留；新增 A1f–A1i 四閘
③ ★ 真漂移：docs/42「2.98×10¹³ GeV²」應為 2.98×10⁴（指數筆誤），已傳播 docs/07、docs/24；
   判詞不變。新增 scripts/29：138 個 4+ 位小數斷言，孤兒 0，46 個量級形態全符
⑦ 四件套水位 ＝ %s（28 支正典，現算）
新禁則 M6（掃描器排除自身日誌／回聲池）、M7（量級感知核）
```
""" % W)
print("final_result -> 補記二十四")
