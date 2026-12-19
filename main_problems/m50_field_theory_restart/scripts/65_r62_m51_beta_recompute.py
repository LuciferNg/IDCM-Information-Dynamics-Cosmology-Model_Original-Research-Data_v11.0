#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
65_r62_m51_beta_recompute.py — R62：核 M51 R34/R36 之新係數並重算我方表

判準凍結（先於執行寫定，禁事後改）：
 G1 β₁(n_f,N_c,n_s) = n_f + 2·N_c·n_s + 2（M51 R34「y 制」）；給定四個 IDCM/文獻點必須逐點相等
 G2 SM 制 = β₁/2；兩個 sector 之分解必須同時命中：輕子 5/2 = 3/2 + 1、夸克 9/2 = 3/2 + 3
 G3 GNY 極限：(n_f,n_s) = (1,1) ⟹ β₁ = 2·N_c + 3（∀N_c）；與 arXiv:1703.08801 eq.5 之 3 + 2N 逐 N 相等
 G4 β₁ = 5 之解唯一性：搜 (1≤n_f≤6, N_c∈{1,3}, 1≤n_s≤5) ⟹ 恰一解且為 (1,1,1)（無色 Dirac + 實純量）
 G5 有內容下限：任何 N_c = 3 且 n_f,n_s ≥ 1 ⟹ β₁ ≥ 9 > 5 ⟹ 錨值 5 對夸克 sector 係結構 no-go
 G6 我方 docs/116 §六 新表逐值與本腳本一致（文檔-計算一致性）
輸出：data/65_r62_m51_beta_recompute.json
"""
import json, os, re, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def beta1(n_f, N_c, n_s):
    return n_f + 2 * N_c * n_s + 2


checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


# ---- G1
pts = {(1, 1, 1): 5, (1, 3, 1): 9, (1, 3, 2): 15, (1, 3, 4): 27}
bad = {k: (beta1(*k), v) for k, v in pts.items() if beta1(*k) != v}
rec("G1", "β₁ = n_f + 2N_c n_s + 2 四點", not bad,
    "；".join(f"({k[0]},{k[1]},{k[2]})={beta1(*k)}" for k in pts) + f"｜不符 {bad}")

# ---- G2
lep = beta1(1, 1, 1) / 2
quk = beta1(1, 3, 1) / 2
ok2 = (lep == 2.5 and quk == 4.5 and abs(1.5 + 1.0 - lep) == 0 and abs(1.5 + 3.0 - quk) == 0)
rec("G2", "SM 制雙 sector 分解", ok2,
    f"輕子 {beta1(1,1,1)}/2 = {lep} = 3/2 + 1｜夸克 {beta1(1,3,1)}/2 = {quk} = 3/2 + 3")

# ---- G3
gny = [(N, beta1(1, N, 1), 3 + 2 * N) for N in range(1, 13)]
ok3 = all(a == b for _, a, b in gny)
rec("G3", "GNY 極限 2N+3", ok3,
    "N=1..12 逐點：" + ";".join(f"{N}:{a}={b}" for N, a, b in gny[:4]) + " …（全等）" if ok3 else str(gny))

# ---- G4
sols = [(nf, nc, ns) for nf in range(1, 7) for nc in (1, 3) for ns in range(1, 6)
        if beta1(nf, nc, ns) == 5]
rec("G4", "β₁ = 5 解唯一", sols == [(1, 1, 1)], f"解集 = {sols}")

# ---- G5
lows = [(nf, nc, ns, beta1(nf, nc, ns)) for nf in range(1, 7) for nc in (3,) for ns in range(1, 6)]
mn = min(v for *_, v in lows)
argmn = [t for t in lows if t[3] == mn]
rec("G5", "有色下限 ≥ 9 > 5", mn == 9, f"min = {mn}（{argmn[0][:3]}）⟹ 錨值 5 結構 no-go")

# ---- G6
doc = os.path.join(ROOT, "docs", "116_m51_r18_r19_absorption.md")
txt = open(doc, encoding="utf-8").read()
sec = txt.split("## §七")[-1] if "## §七" in txt else ""
want = {("1", "3", "1"): 9, ("1", "3", "2"): 15, ("1", "3", "4"): 27, ("1", "1", "1"): 5}
found = {}
for m in re.finditer(r"\(n_f,\s*N_c,\s*n_s\)\s*=\s*\((\d+),\s*(\d+),\s*(\d+)\)[^\n]{0,40}?=\s*(\d+)", sec):
    found[(m.group(1), m.group(2), m.group(3))] = int(m.group(4))
ok6 = all(found.get(k) == v for k, v in want.items()) and len(found) >= 4
rec("G6", "docs/116 §六 表與計算一致", ok6, f"文檔抓到 {len(found)} 點：{found}｜期望 {want}")

npass = sum(c["ok"] for c in checks)
out = {"script": "65_r62_m51_beta_recompute.py", "round": "R62",
       "n_total": len(checks), "n_pass": npass, "n_fail": len(checks) - npass,
       "checks": checks}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "65_r62_m51_beta_recompute.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={npass} FAIL={len(checks)-npass} checks={len(checks)} → data/65_r62_m51_beta_recompute.json written")
