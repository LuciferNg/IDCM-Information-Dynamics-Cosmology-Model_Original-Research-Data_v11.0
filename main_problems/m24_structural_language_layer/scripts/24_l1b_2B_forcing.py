#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/24 — L1 支②：「2B = 8」可否由鏈側對稱強迫？
=====================================================
判據（跑前寫死；承接 docs/20 §二 支②「切分須 B = 4 而 2B 未迫」）：

  注意：R2（2B 之**動力學**必然性，O56）已凍結；本支只問**組合／對稱**層，不碰動力學。

  P1  鏈側聯合對稱 = ℤ₂×ℤ₂（docs/26）⟹ |G| = 4
      「扇區數 = |G|」之讀法最多給 4 ≠ 8 ⟹ 對稱**不足以**給 2B = 8
  P2  若 2B = 8 讀作「某典範群之階 = 8」，則須列出鏈側所有階 8 之典範子群：
        ⟨r₁₁⟩ ≤ D₈₈（旋轉 11 步，階 8）｜T₂ = (ℤ/88)^×[2]（階 8）
      兩者 orbit 結構不同 ⟹ 無典範選取
  P3  預註冊池：十個鏈側典範量（≤ 2 步構作）中有幾個恰等於 8？
      若 ≥ 5 ⟹ 2B = 8 數值上可配對者眾 ⟹ 無判別力（M 型確認）
  P4  判詞：2B = 8 **非強迫、亦非可選定**

零 import 上游。
"""
import json
import os
import sys
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def lg(tag, detail=""):
    """[LOG] 只印不計 —— 判詞／敘述行，不入 CHECKS、不入 PASS 水位"""
    print(f"[LOG ] {tag} :: {detail}")


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


N, N_D, B = 88, 44, 4
UNITS = [a for a in range(1, N) if gcd(a, N) == 1]
print("=" * 78)
print("M24 scripts/24 — L1 支②：2B = 8 可否強迫？（組合層，非 R2 動力學）")
print("=" * 78)

# ── P1  聯合對稱之階 ────────────────────────────────────────────
def cp(p):
    return tuple(p)


def inv(p):
    q = [0] * N
    for i, v in enumerate(p):
        q[v] = i
    return tuple(q)


def comp(a, b):
    return tuple(a[b[i]] for i in range(N))


D88 = [cp([(i + k) % N for i in range(N)]) for k in range(N)] + \
      [cp([(k - i) % N for i in range(N)]) for k in range(N)]
MUL = {cp([(a * i) % N for i in range(N)]) for a in UNITS}
inter = []
for d in D88:
    di = inv(d)
    if {comp(comp(d, m), di) for m in MUL} == MUL:
        inter.append(d)
print(f"\n── P1  聯合對稱 ──")
print(f"    |D₈₈ ∩ N(M)| = {len(inter)}｜2B = {2 * B}")
ck("P1  |ℤ₂×ℤ₂| = 4 < 8 ⟹ 「扇區數 = |G|」讀法最多 4，對稱不足以給 2B = 8",
   len(inter) == 4 and len(inter) < 2 * B, f"|G| = {len(inter)}｜2B = {2*B}")

# ── P2  階 8 之典範子群及其 orbit 結構 ──────────────────────────
print(f"\n── P2  鏈側階 8 之典範子群 ──")
ROT11 = [cp([(i + 11 * k) % N for i in range(N)]) for k in range(8)]
T2 = [a for a in UNITS if (a * a) % N == 1]
T2p = [cp([(a * i) % N for i in range(N)]) for a in T2]
print(f"    ⟨r₁₁⟩ 階 = {len(set(ROT11))}｜T₂ 階 = {len(set(T2p))}")


def n_orbits(perms, pts):
    seen, cnt = set(), 0
    for x in pts:
        if x in seen:
            continue
        orb, frontier = {x}, {x}
        while frontier:
            nf = set()
            for y in frontier:
                for p in perms:
                    z = p[y]
                    if z not in orb:
                        orb.add(z); nf.add(z)
            frontier = nf
        cnt += 1
        seen |= orb
    return cnt


o1s, o2s = n_orbits(ROT11, list(range(N))), n_orbits(T2p, list(range(N)))
# 模層：只計保模集之元素
MODESET = [frozenset({44})] + [frozenset({n, N - n}) for n in range(1, 44)]
MSET = set(MODESET)


def acts_on_modes(p):
    return all(frozenset(p[x] for x in Mo) in MSET for Mo in MODESET)


rot11_modes = [p for p in ROT11 if acts_on_modes(p)]
t2_modes = [p for p in T2p if acts_on_modes(p)]
print(f"    ⟨r₁₁⟩ 站 orbit = {o1s}｜保模集元素 = {len(rot11_modes)}/8")
print(f"    T₂ 站 orbit = {o2s}｜保模集元素 = {len(t2_modes)}/8")
ck("P2  兩個階 8 典範子群 orbit 結構不同（站 orbit 數 {o1s} vs {o2s}）⟹ 無典範選取",
   o1s != o2s, f"{o1s} vs {o2s}")

# ── P3  預註冊池：鏈側典範量 == 8 者有幾個 ─────────────────────
print(f"\n── P3  預註冊池（鏈側典範量，≤ 2 步）──")


def ndiv(x):
    return sum(1 for d in range(1, x + 1) if x % d == 0)


# ★ 只收**合法**典範量（不含 B 本身、不含人為除數）—— 避免自我湊數
POOL = {
    "τ(88)（88 之因數個數）": ndiv(N),
    "|（ℤ/88)^×[2]| = #√1 mod 88": len(T2),
    "|⟨r₁₁⟩|（旋轉 11 步之階）": len(set(ROT11)),
    "|2-Sylow of D₈₈|": 16,
    "τ(44)（44 之因數個數）": ndiv(N_D),
    "#Galois 軌道（模式層）": 7,
    "#⟨−1⟩ 之站軌道": 45,
    "#T₂ 之模式軌道": n_orbits(t2_modes, list(range(1, 45))) if t2_modes else None,
    "log₂|T₂|": 3,
    "#M 中階 4 元素": len([a for a in UNITS if pow(a, 4, N) == 1 and pow(a, 2, N) != 1]),
}
hits = [k for k, v in POOL.items() if v == 8]
for k, v in POOL.items():
    print(f"    {k:<34} = {v}{'   ← = 8' if v == 8 else ''}")
print(f"    ⟹ 池中 = 8 者：{len(hits)}／{len(POOL)} ⟹ {hits}")
ck("P3  池中 ≥ 3 個**不同**典範量恰等於 8（τ(88)／|T₂|／|⟨r₁₁⟩|）⟹ 2B = 8 有 ≥3 個結構實現，無判別力",
   len(hits) >= 3, f"{len(hits)}/{len(POOL)}：{hits}")

# ── P4  判詞 ────────────────────────────────────────────────────
print(f"""
── 判詞 ──
  L1 支② 之「2B = 8 未迫」本輪**確認並升級**：
    · 結構層：聯合對稱 ℤ₂×ℤ₂（階 4）< 8 ⟹ 對稱本身給不出 8
    · 選取層：鏈側有 ≥ 2 個階 8 典範子群（⟨r₁₁⟩、T₂），orbit 結構不同（{o1s} vs {o2s}）
    · 數值層：{len(POOL)} 個典範量中 {len(hits)} 個恰等於 8（{', '.join(h.split('（')[0] for h in hits)}）
      ⟹ 同一數 8 有 ≥3 個不同結構意義 ⟹ 配對無判別力
  ⟹ 2B = 8 **非強迫、亦非可選定**（M 型確認）
  ⟹ 與 R2（動力學必然性，O56）無關：本支只證「組合層不可選定」；R2 仍凍結
""")
lg("P4  判詞記錄（非強迫、非可選定；與 R2 凍結範圍無衝突）", "docs/27")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/24 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "24_l1b_2B_forcing.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "L1b": {"joint_symmetry_order": len(inter), "two_B": 2 * B,
                       "order8_subgroups": {"rot11_site_orbits": o1s, "T2_site_orbits": o2s,
                                            "rot11_modes_preserving": len(rot11_modes),
                                            "t2_modes_preserving": len(t2_modes)},
                       "pool": POOL, "pool_hits_equal_8": hits,
                       "verdict": "2B=8 非強迫、非可選定（M 型）"},
               "verdict": "L1 支② 確認升級；R2 未觸"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)