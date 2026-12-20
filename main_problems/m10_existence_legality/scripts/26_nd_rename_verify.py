#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/26 — R30：`N_d` 正名（M31 三封入向，S21／S38 記錄層審計）

問題（M31 `b3eceef3`／`1349a003`／`2b24edbe`，三封同項）
  `docs/04_topology_gate.md` §四 T2b 首行原寫：
      `N_d = 88 = 8 × 11，N_gen = 3，88 mod 3 = 1 ≠ 0`
  算術全對（8×11 = 88、88 mod 3 = 1），但**符號錯**：正典 `N_d = 44`（半維度），
  鏈長應寫 `N = 88 = 2N_d`。

本腳本：以**三路自核**（不引用 M31 數字）重建正典，並機核全 corpus 無殘留誤用。
  ① `Σ_{n=1..44} 4sin²(πn/88) = 90`（索引域 1..44 ⟹ `N_d = 44`）
  ② `B(N_d+1)/2`，`B = 4`：`N_d = 44 ⟹ 90 ✅`；`N_d = 88 ⟹ 178 ✗`（互鎖）
  ③ `C(N_d,2) = C(44,2) = 946`（價對數 T-A10／T-A12）
  ④ `88 mod 3 = 1`、`44 mod 3 = 2` ⟹ T2b 論證對兩種 token **皆成立**（故本修正純符號、不動結論）

執行：/usr/bin/python3 scripts/26_nd_rename_verify.py
"""
import json
import os
import re
from mpmath import mp, mpf, sin, pi

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PASS, FAIL = [], []


def ck(tag, cond, msg):
    (PASS if cond else FAIL).append(tag)
    print(f"  [{'PASS' if cond else 'FAIL'}] {tag}  {msg}")


print("=" * 78)
print("M10 R30 — `N_d` 正名（N_d = 44；N = 88 = 2N_d）")
print("=" * 78)

# ------------------------------------------------------------------ C1
print("\n[C1] 索引域核心：Σ_{n=1..44} 4sin²(πn/88)")
N = 88
s44 = sum(4 * sin(pi * mpf(n) / N) ** 2 for n in range(1, 45))
s43 = sum(4 * sin(pi * mpf(n) / N) ** 2 for n in range(1, 44))
print(f"     Σ(n=1..43) = {mp.nstr(s43, 20)}")
print(f"     Σ(n=1..44) = {mp.nstr(s44, 20)}")
ck("C1.1 Σ(1..43) = 86（代數：176 之半減 n=44 項）", abs(s43 - 86) < mpf("1e-25"), mp.nstr(s43, 15))
ck("C1.2 Σ(1..44) = 90 ⟹ 索引域 1..44 ⟹ `N_d = 44`", abs(s44 - 90) < mpf("1e-25"), mp.nstr(s44, 15))

# ------------------------------------------------------------------ C2
print("\n[C2] 互鎖：`Σγ = B(N_d+1)/2`，B = 4")
for Nd in (44, 88):
    v = 4 * (Nd + 1) / 2
    print(f"     N_d = {Nd} ⟹ Σγ = {v}")
ck("C2.1 N_d = 44 給 90（與 C1 一致）", 4 * 45 / 2 == 90, "90")
ck("C2.2 N_d = 88 給 178 ⟹ 反證 `N_d = 88` 不可用", 4 * 89 / 2 == 178, "178")

# ------------------------------------------------------------------ C3
print("\n[C3] 價對數 `C(N_d,2)`")
c44 = 44 * 43 // 2
print(f"     C(44,2) = {c44}")
ck("C3.1 C(44,2) = 946", c44 == 946, str(c44))

# ------------------------------------------------------------------ C4
print("\n[C4] T2b 論證對 token 之穩健性（純符號修正之依據）")
print(f"     88 mod 3 = {88 % 3}；44 mod 3 = {44 % 3}")
ck("C4.1 88 mod 3 = 1 ≠ 0 且 44 mod 3 = 2 ≠ 0 ⟹ 結論不依 token", 88 % 3 != 0 and 44 % 3 != 0,
   "3 ∤ 88 亦 3 ∤ 44")

# ------------------------------------------------------------------ C5
print("\n[C5] corpus 掃描：M10 內不得再有 `N_d = 88` 式誤用")
SKIP_SELF = {"26_nd_rename_verify.py", "30_r30_m31_nd_rename.md"}
pat = re.compile(r"N_d\s*[=＝]\s*88")
hits = []
for sub in ("docs", "scripts"):
    d = os.path.join(ROOT, sub)
    for fn in os.listdir(d):
        if not fn.endswith((".md", ".py")):
            continue
        # 引述錯誤字串者排除（本腳本 ＋ 修正記錄本身）；其餘一律掃
        if fn in SKIP_SELF:
            continue
        p = os.path.join(d, fn)
        for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
            if pat.search(ln):
                hits.append(f"{sub}/{fn}:{i}")
print(f"     命中 = {len(hits)}  {hits}")
ck("C5.1 `N_d = 88` 殘留 = 0", len(hits) == 0, str(hits))

# ------------------------------------------------------------------ C6
print("\n[C6] 修正行內容確認（`docs/04` §四 T2b）")
line = [ln for ln in open(os.path.join(ROOT, "docs", "04_topology_gate.md"), encoding="utf-8") if "8 × 11" in ln]
print("     ", line[0].strip() if line else "（未找到）")
ok_line = bool(line) and "N = 88" in line[0] and "N_d = 44" in line[0]
ck("C6.1 該行寫 `N = 88` 並標 `N_d = 44`", ok_line, line[0].strip()[:60] if line else "—")

# ------------------------------------------------------------------ C7
print("\n[C7] 正典登記")
ck("C7.1 正典：N = 88（鏈長）／N_d = 44（半維度 = N/2）", N == 88 and 44 == N // 2, "88 = 2×44")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "26_nd_rename_verify.py", "role": "R30 N_d 正名（M31 三封同項）",
       "canonical": {"N_chain": 88, "N_d": 44, "relation": "N = 2·N_d"},
       "sum_gamma_check": {"sum_1_43": mp.nstr(s43, 20), "sum_1_44": mp.nstr(s44, 20)},
       "locked": {"B": 4, "Sigma_gamma_44": 90, "Sigma_gamma_88_wrong": 178},
       "C_Nd_2": c44, "mod3": {"N": 88 % 3, "N_d": 44 % 3},
       "residual_Nd_88_hits": hits, "scan_scope": "docs/*.md + scripts/*.py，排除引述者（26 腳本、docs/30）", "skipped": sorted(SKIP_SELF),
       "fixed_line": line[0].strip() if line else None,
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "26_nd_rename.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/26_nd_rename.json 已寫")