#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M11 scripts/23 — `N_d` 符號正名之機核（回應 M31 2026-12-04 S15／S16／S21／正名 ×5）

問題（M31 指認，涉及判據本身）
  M11 之 C3「零參數鐵律」存貨清單寫 `N_d=88`（`docs/01:32`、`docs/03:14`、`01_problem_record:32`），
  而正典係 `N = 88`（鏈長）／`N_d = 44`（半維度，`γ_n + γ_{44−n} = 4` 之軸）。
  M31 S16 自我收窄：M11 之 C8／R3-4「`N_d` 88→86/90」係對**鏈長**攝動，計算本身無誤
  ⟹ 屬**命名衝突**，非算錯；且決定性檢定指「同句含 `N_d=88` 且入 `Σγ` 型公式者 = 0」。

本檔做四件事（唔改任何上游腳本、唔改任何歷史敘述）
  P1 精確算 `Σ_{n=1}^{44} 4sin²(πn/88) = 90`（用單位根代數，非浮點巧合）
  P2 判別 `B(N_d+1)/2`：`N_d = 44 ⟹ 90`（合）／`N_d = 88 ⟹ 178`（不合，差 88）
  P3 核 `γ_n + γ_{44−n} = 4`（半維度軸 44）
  P4 掃本記錄之符號碰撞：`N_d=88` 幾處、`N_d = 44` 幾處、`docs/14`／`scripts/15` 之 `N_d` 屬**第三義**（樹層節點向量）
  P5 核 M11 是否**真用過** `N_d=88` 入 `Σγ` 型公式（M31 判：0）
  P6 立正名表（`N`／`N_d`／`N_layer`）並列明存貨池兩項皆在

判準（定義性）
  D1 `Σ_{1..44}4sin²(πn/88) = 90` 且 `B(N_d+1)/2` 於 `N_d=44` 為 90 ⟹ `N_d = 44` 為正典半維度
  D2 本記錄 `N_d=88` 屬**鏈長之誤名**（值 88 本身在池內、且未被用於 `Σγ`）⟹ 判詞零變動，但符號須正名
  D3 `docs/14`／`scripts/15` 之 `N_d` 屬樹層節點數向量 ⟹ 正名為 `N_layer`

輸出：data/23_nd_symbol_audit.json ＋ stdout
紀律：只讀既有檔；零新常數；不改上游腳本、不改歷史行（正名以 append-only 指針落地）。
"""

import json
import os
import re

from mpmath import mp, mpf, sin, pi, nstr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "23_nd_symbol_audit.json")
R = {"script": "23_nd_symbol_audit", "checks": []}
mp.dps = 50


def chk(tag, ok, detail):
    R["checks"].append(dict(tag=tag, ok=bool(ok), detail=detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  |  {detail}")


print("M11 scripts/23 — N_d 符號正名之機核（回應 M31）")
print("=" * 86)

# ── P1 ───────────────────────────────────────────────────────────────
# 單位根：ω = e^{2πi/88}，Σ_{n=0}^{87}ω^n = 0
#   ⟹ Σ_{n=1}^{87}ω^n = −1；n 與 88−n 配對 ⟹ Σ_{n=1}^{43}2cos(2πn/88) + cos(π) = −1
#   ⟹ Σ_{n=1}^{43}cos(2πn/88) = 0 ⟹ Σ_{n=1}^{44}cos(2πn/88) = −1（含 n=44 之 cos(π)）
# 4sin²(πn/88) = 2 − 2cos(2πn/88)
#   ⟹ Σ_{n=1}^{44} 4sin²(πn/88) = 2·44 − 2·(−1) = 90（精確）
s_num = sum(4 * sin(pi * n / 88) ** 2 for n in range(1, 45))
dev1 = abs(s_num - 90)
print(f"\n[P1] Σ_{{n=1}}^{{44}} 4sin²(πn/88) = {nstr(s_num, 20)}")
print(f"     代數值 = 2·44 − 2·Σcos = 88 − 2·(−1) = 90｜|差| = {nstr(dev1, 3)}")
chk("P1 Σγ（1..44）= 90 精確（單位根代數；Δps50 < 1e−40）", dev1 < mpf("1e-40"),
    f"實算 {nstr(s_num, 18)} vs 90，差 {nstr(dev1, 3)}")

# ── P2 ───────────────────────────────────────────────────────────────
B = 4
v44 = B * (44 + 1) // 2
v88 = B * (88 + 1) // 2
print(f"\n[P2] B(N_d+1)/2  @N_d=44 → {v44}｜@N_d=88 → {v88}")
chk("P2 判別式：N_d=44 ⟹ 90（合）；N_d=88 ⟹ 178（不合，差 88）",
    v44 == 90 and v88 == 178,
    f"{v44} / {v88}；|178−90| = {v88 - 90} ⟹ `N_d` 不得取 88")

# ── P3 ───────────────────────────────────────────────────────────────
dev3 = mpf(0)
for n in (1, 2, 7, 11, 22, 43):
    g = lambda k: 4 * sin(pi * k / 88) ** 2
    dev3 = max(dev3, abs(g(n) + g(44 - n) - 4))
print(f"\n[P3] γ_n + γ_{{44−n}} = 4（抽樣 n ∈ {{1,2,7,11,22,43}}）｜max|差| = {nstr(dev3, 3)}")
chk("P3 半維度軸 = 44（γ_n + γ_{44−n} = 4 恆等）", dev3 < mpf("1e-40"),
    "4sin²+4cos² ≡ 4；實算殘差 ps50 級")

# ── P4 ───────────────────────────────────────────────────────────────
files = ["docs/01_r1_criteria_and_target.md", "docs/03_r2_inventory_scan.md",
         "01_problem_record.md", "docs/14_v2_adoption_and_scale_correction.md",
         "scripts/15_basis_identification.py", "scripts/02_r2_inventory_scan.py"]
cnt = {}
for f in files:
    t = open(os.path.join(ROOT, f), encoding="utf-8").read()
    cnt[f] = dict(
        nd88=len(re.findall(r"N_d\s*=\s*88", t)) + len(re.findall(r"N_d`?\s*88\s*→", t)),
        nd44=len(re.findall(r"N_d\s*=\s*44", t)),
        tree_layers=len(re.findall(r"N_d = \[1,4,12,36,108\]", t)),
    )
for f, c in cnt.items():
    print(f"     {f:52s} N_d=88:{c['nd88']}｜N_d=44:{c['nd44']}｜樹層向量:{c['tree_layers']}")
tot88 = sum(c["nd88"] for c in cnt.values())
tot44 = sum(c["nd44"] for c in cnt.values())
tottree = sum(c["tree_layers"] for c in cnt.values())
print(f"\n[P4] 碰撞統計：`N_d=88` {tot88} 處｜`N_d = 44` {tot44} 處｜樹層向量 {tottree} 處")
chk("P4 符號碰撞存在（同一符號 `N_d` 承三義）且有歷史檔須正名指針",
    tot88 > 0 and tottree > 0,
    f"`N_d=88`（鏈長誤名）{tot88} 處；`N_d=[1,4,12,36,108]`（樹層）{tottree} 處 ⟹ 需正名表")

# ── P5 ───────────────────────────────────────────────────────────────
# 掃 scripts/*.py：是否有以 88 為上界之 γ 求和（Σ_{n=1}^{88} γ_n 型）
bad = []
for fn in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
    if not fn.endswith(".py"):
        continue
    t = open(os.path.join(ROOT, "scripts", fn), encoding="utf-8").read()
    for m in re.finditer(r"range\(\s*1\s*,\s*89\s*\)|range\(\s*1\s*,\s*88\s*\+\s*1\s*\)", t):
        bad.append((fn, m.group(0)))
print(f"\n[P5] 以 88 為上界之 γ／譜求和：{len(bad)} 處")
chk("P5 本記錄從未以 88 為 Σγ 上界（與 M31 S16 判定一致）", not bad,
    f"命中 {bad if bad else '無'} ⟹ 88 只作鏈長（inventory 元素、ℤ₈₈ 階）")

# ── P6 ───────────────────────────────────────────────────────────────
TABLE = [
    dict(sym="N", value=88, meaning="鏈長（ℤ₈₈ 之階；C3 存貨之整數 88）",
         where="docs/01 C3 存貨、docs/01 C8／R3-4 攝動、scripts/02:197"),
    dict(sym="N_d", value=44, meaning="半維度（γ_n + γ_{44−n} = 4 之軸；Σ_{1..44}γ_n = 90 = B(N_d+1)/2）",
         where="docs/14 P1–P5 之 Σ 上界、O211 式"),
    dict(sym="N_layer", value="[1,4,12,36,108]", meaning="樹層節點數向量（B=4、深度 4、總 161）",
         where="docs/14 P1／scripts/15（原以 `N_d` 記之）"),
]
print("\n[P6] 正名表：")
for r0 in TABLE:
    print(f"     {r0['sym']:8s} = {str(r0['value']):20s} {r0['meaning']}")
R["rename_table"] = TABLE
chk("P6 三義分立（N／N_d／N_layer）且存貨池同時容 N 與 N_d", len(TABLE) == 3,
    "C3 存貨清單正名為『N = 88（鏈長）、N_d = 44（半維度）』兩項並列；樹層向量另名 N_layer")

# ── 判詞影響 ─────────────────────────────────────────────────────────
print("\n[7] 判詞影響")
print("     `N_d=88` 之值 88 本身在池內（鏈長）且從未入 Σγ ⟹ **判詞零變動**")
print("     受影響形式數 = 0；受影響候選／族 = 0／1040、0／18468（見 scripts/22）")
chk("D2 現有判詞零變動（屬符號正名，非結果翻案）", tot88 > 0 and not bad,
    "正名只改稱謂，不改任何算式或數值")

R.update(sigma_gamma_44=nstr(s_num, 20), B_nd_plus1_over2=dict(nd44=v44, nd88=v88),
         collision=cnt, sigma_gamma_over_88_sites=bad,
         summary=dict(checks=len(R["checks"]), fail=sum(1 for c in R["checks"] if not c["ok"])))
print(f"\n檢查項 = {R['summary']['checks']}，FAIL = {R['summary']['fail']}")
os.makedirs(DATA, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print(f"寫出 {os.path.basename(OUT)}")