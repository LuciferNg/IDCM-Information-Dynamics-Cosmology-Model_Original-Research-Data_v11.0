#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R32 收尾：③ 數字無漂移 —— docs/42 之 2.98×10¹³ 係 2.98×10⁴ 之筆誤（已傳播 4 處）；
另為 script 20 補小數形 provenance、為 script 29 加「分數求值」抽取。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8") as fh:
        fh.write(s)


# ── 1. script 20：補小數形（provenance 用；不改任何判據）─────────
p = os.path.join(ROOT, "scripts", "20_r21_kappa_moot.py")
t = rd(p)
old = '''    "best_spread": str(best["spread"]),'''
new = '''    "best_spread": str(best["spread"]),
    "best_spread_dec": float(best["spread"]),
    "pairs_dec": [{"pairing": r["pairing"], "spread": float(r["spread"])} for r in rows],'''
assert old in t
wr(p, t.replace(old, new))
print("20: + best_spread_dec / pairs_dec（provenance）")

# ── 2. script 29：分數求值（data 內 'a/b' 字串）────────────────
p = os.path.join(ROOT, "scripts", "29_number_provenance_scan.py")
t = rd(p)
old = '''    elif isinstance(obj, str):
        out.extend(NUM.findall(obj))'''
new = '''    elif isinstance(obj, str):
        out.extend(NUM.findall(obj))
        for m in re.finditer(r"(\\d{6,})/(\\d{4,})", obj):   # 'a/b' 精確有理數 → 求值
            out.append(repr(int(m.group(1)) / int(m.group(2))))'''
assert old in t
t = t.replace(old, new)
# 同時把 logs 內之分數亦求值
old2 = '''    raw.extend(NUM.findall(rd(f)))'''
new2 = '''    _lg = rd(f)
    raw.extend(NUM.findall(_lg))
    for m in re.finditer(r"(\\d{6,})/(\\d{4,})", _lg):
        raw.append(repr(int(m.group(1)) / int(m.group(2))))'''
assert old2 in t
wr(p, t.replace(old2, new2))
print("29: + 分數求值")

# ── 3. docs/42：就地指針 ＋ §更正 ───────────────────────────────
p = os.path.join(ROOT, "docs", "42_r21_result.md")
t = rd(p)
t = t.replace("   最佳配對（u-d, c-s, t-b）之離散 = 2.98×10¹³ GeV²（相對量級 ≈ 1）。",
              "   最佳配對（u-d, c-s, t-b）之離散 = 2.98×10¹³ GeV²（相對量級 ≈ 1）。\n"
              "   > ⚠️ 上式指數為筆誤（原文保留）：正確為 **2.98×10⁴ GeV²**"
              "（= 298043637171433/10000000000），詳見本檔 §更正（R32）。")
t = t.replace("Z3  6 配對之差值非常數；最佳離散 2.98e13 GeV²                     PASS ×2",
              "Z3  6 配對之差值非常數；最佳離散 2.98e13 GeV²                     PASS ×2"
              "   ※ 見 §更正（R32）：應為 2.98e4 GeV²")
t += """
---

## §更正（R32，2026-12-19；append-only）—— 最佳離散度之數量級

```text
原文（§一 ③ 與 §Z3 行）：最佳離散 = 2.98×10¹³ GeV²
更正：= 2.98×10⁴ GeV²（精確 = 298043637171433/10000000000 GeV²）

依據（機核，scripts/29 之量級感知核 Z4 抓出；scripts/20 之 data 直接給出）：
  data/20_r21_kappa_moot.json 之 best_spread = "298043637171433/10000000000" = 29804.36…
  scripts/20 之 Z3.b 原文亦印 "離散 = 298043637171433/10000000000 GeV²"
⟹ 判詞不變（「離散 ≫ 容差 ⟹ 配對全敗」在 10⁴ 與 10¹³ 皆成立），
   但引用時必須用 2.98×10⁴；指數 13 係筆誤，不是單位換算。
傳播：docs/07（§三十三 更正）、docs/24（§二十四 更正）已同步加註。
```
"""
wr(p, t)
print("42: inline pointer + §更正")

# ── 4. docs/07 ledger：追加更正節（錨檔尾）──────────────────────
p = os.path.join(ROOT, "docs", "07_synthesis_ledger.md")
t = rd(p)
t += """
---

## §三十二 R32 更正（2026-12-19；append-only）—— R21 最佳離散度之指數

```text
§二十七（R21 輪）記「最佳離散 2.98e13 GeV²」⟹ 指數筆誤：正確 = 2.98e4 GeV²
（精確 298043637171433/10000000000；data/20 之 best_spread 即此值）
判詞不變；引用請用 2.98e4。詳 docs/42 §更正（R32）。
```
"""
wr(p, t)
print("07: appended correction")

# ── 5. docs/24 殘留：追加 §二十四 ───────────────────────────────
p = os.path.join(ROOT, "docs", "24_residual_open_problems.md")
t = rd(p)
t += """
---

## §二十四 R32 更正（2026-12-19；append-only）—— R21 離散度指數

```text
§九（R21 條）記「最佳離散 2.98e13 GeV²」⟹ 正確 = 2.98e4 GeV²（data/20 best_spread）。
判詞（6 配對全敗）不變。docs/42 §更正（R32）為權威。
```
"""
wr(p, t)
print("24: appended correction")
