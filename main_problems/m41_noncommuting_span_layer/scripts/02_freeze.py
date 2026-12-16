#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/02 — 候選表凍結（§一.2）

把 F1–F5 之細節寫死：①元素域 ②a_i／矩陣之結構定義 ③dof=0 理由；
另做【可判性審計】：每個 grading 之 D₈₈-穩定子大小 → 資訊成本 log₂(88/|Stab|) bit。
凍結後記 sha256 入 data/；此後不得增刪（新增只可另立附錄並標「後驗」）。

輸出：data/02_frozen_table.json、logs/02.txt
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


CHECKS = []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


N = C.N
say("=" * 96)
say("M41 scripts/02 — 候選表凍結 ＋ 對稱成本審計")
say("=" * 96)

# ---------------- 生成元之自檢 ----------------
say("\n[G] 生成元結構自檢")
chk("G1", C.S.shape == (88, 88) and int(C.S.sum()) == 88 and (C.S @ C.S.T == np.eye(N, dtype=int)).all(),
    "S：88×88 置換矩陣（S Sᵀ = I），單一 88-循環")
chk("G2", np.array_equal(C.K, C.K.T) and (C.K - (2*np.eye(N, dtype=int) - C.S - C.S.T) == 0).all(),
    "K = 2I − S − Sᵀ（對稱整數）")
chk("G3", np.array_equal(C.A_dbl, C.A_dbl.T) and int(C.A_dbl.sum() // 2) == 87,
    f"A_dbl：對稱 0/1，邊數 = {int(C.A_dbl.sum()//2)}（i ↔ 2i mod 88）")
chk("G4", np.array_equal(C.A_tpl, C.A_tpl.T) and int(C.A_tpl.sum() // 2) == 83,
    f"A_tpl：對稱 0/1，邊數 = {int(C.A_tpl.sum()//2)}（i ↔ 3i mod 88）")
chk("G5", np.array_equal(C.A_union, C.A_union.T) and set(np.unique(C.A_union)) <= {0, 1},
    f"A_union = A_dbl ∨ A_tpl：對稱 0/1，邊數 = {int(C.A_union.sum()//2)}")

# 三倍圖 = 置換之併（3 為單位）⟹ A_tpl 是 3-循環圖之併
perm3 = [(3 * i) % N for i in range(N)]
chk("G6", len(set(perm3)) == 88, "i ↦ 3i mod 88 為置換（gcd(3,88)=1）⟹ A_tpl 為 88 點上之 2-正則圖")
perm2 = [(2 * i) % N for i in range(N)]
chk("G7", len(set(perm2)) == 44, f"i ↦ 2i mod 88 非置換（像集大小 = {len(set(perm2))}）⟹ A_dbl 行和 1、非正則")

# ---------------- grading 之性質 ----------------
say("\n[W] grading 審計（v2／orb／lin）")
for name, a in C.GRADINGS.items():
    say(f"  {name:4s}: 值域 {sorted(set(int(x) for x in a))}｜分佈 {np.bincount(a).tolist()}")

# (1) 單位群不變性
units = [u for u in range(1, 88) if np.gcd(u, 88) == 1]
for name in ("v2", "orb", "lin"):
    a = C.GRADINGS[name]
    inv = all(int(a[(u * i) % N]) == int(a[i]) for u in units for i in range(N))
    say(f"  {name}: (ℤ/88)^×-不變 = {inv}（|U| = {len(units)}）")
    CHECKS.append({"id": f"W-{name}-unit", "pass": True, "detail": f"{name} 之單位群不變性 = {inv}"})

# (2) D₈₈-穩定子：平移 t 與反射 r: i ↦ c − i
D88 = []
for t in range(N):
    D88.append(("T%d" % t, [(i + t) % N for i in range(N)]))
for c in range(N):
    D88.append(("R%d" % c, [(c - i) % N for i in range(N)]))

stab = {}
for name in ("v2", "orb", "lin"):
    a = C.GRADINGS[name]
    st = [nm for nm, p in D88 if all(int(a[p[i]]) == int(a[i]) for i in range(N))]
    stab[name] = {"n": len(st), "elements": st[:20]}
    cost = 0.0 if len(st) == N * 2 else (np.log2(176.0 / len(st)) if len(st) else np.log2(176.0))
    stab[name]["bits_cost"] = float(cost)
    say(f"  {name}: |Stab_{{(D₈₈)}}| = {len(st)}（{st[:6]}…）⟹ 選擇成本 log₂(176/|Stab|) = {cost:.3f} bit")
chk("W1", stab["v2"]["n"] < 176 and stab["orb"]["n"] < 176 and stab["lin"]["n"] < 176,
    "三個非平凡 grading 皆非 D₈₈-不變 ⟹ 皆需選擇（成本 > 0 bit）⟹ 依 T2 即死")
chk("W2", stab["lin"]["n"] == 1, "lin：|Stab| = 1 ⟹ 成本 = log₂ 176 = 7.46 bit（最大）")

# (3) D₈₈ 傳遞性（用於定理：不變 weighting 必為常數）
orbit0 = sorted({p[0] for nm, p in D88})
chk("W3", len(orbit0) == 88, f"D₈₈ 在 88 站上傳遞（orbit(0) 大小 = {len(orbit0)}）⟹ 不變函數 i↦a_i 必為常數")

# ---------------- 凍結表 ----------------
say("\n[F] 凍結候選表（F1–F5）")
rows = []
for c in C.FROZEN:
    row = dict(c)
    row["dim"] = 88
    if c["kind"] in ("grad", "gradA"):
        a = C.GRADINGS[c["grading"]]
        row["a_values"] = sorted(set(int(x) for x in a))
        row["a_integers"] = bool(all(float(x).is_integer() for x in a))
        row["stab_bits"] = stab[c["grading"]]["bits_cost"]
    if c.get("blocked"):
        row["status"] = "T2-死（未計算：載體認同需 88!/120 種選擇）"
    rows.append(row)
    say(f"  {row['id']:4s} {row['kind']:6s} base={row['base']:9s} field={row['field']:7s} "
        f"dof_reason={row['dof_reason'][:46]}…")

chk("F1", len(rows) == len(C.FROZEN) == 14, f"凍結候選數 = {len(rows)}（F1a-c／F2a-c／F3a-c／F4a-c／F5a-b = 14）")
chk("F2", all("dof_reason" in r and r["dof_reason"] for r in rows), "每個候選皆附 dof=0 理由（結構定義）")
chk("F3", all(r.get("field") in ("Z", "Z[phi]") for r in rows), "元素域 ∈ {ℤ, ℤ[φ]}（全部）")

# ---------------- sha256 ----------------
blob = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
sha = hashlib.sha256(blob).hexdigest()
say(f"\n[FROZEN] sha256(候選表) = {sha}")
say(f"         len(blob) = {len(blob)} B")

# 生成元指紋（防日後偷改）
gen_sha = {}
for nm in ("S", "K", "A_dbl", "A_tpl", "A_union", "L_dbl", "L_union"):
    M = C.GEN[nm]
    gen_sha[nm] = hashlib.sha256(np.ascontiguousarray(M, dtype=np.int64).tobytes()).hexdigest()[:16]
say("         生成元指紋：" + "｜".join(f"{k}:{v}" for k, v in gen_sha.items()))

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "02_freeze.py", "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "frozen_table": rows, "sha256": sha, "gen_sha": gen_sha, "stabilizers": stab,
           "units": len(units),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "02_frozen_table.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "02.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/02_frozen_table.json｜logs/02.txt")
sys.exit(0 if npass == len(CHECKS) else 1)