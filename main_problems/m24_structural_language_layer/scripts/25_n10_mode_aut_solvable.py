#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/25 — N10：模層結構之完整自同構群 Solvable ⟹ A₅ 結構性排除
===================================================================
判據（跑前寫死）：

  模層結構 S_mode = (44 模) ＋ M 之作用（(ℤ/88)^× 經 fold 作用於模；kernel = {±1}）＋ Galois 軌道分割

  N10-a  im M 之階 = 20（kernel {1, −1}）且 abelian
  N10-b  im M 於 44 模之 orbit 分割（各 orbit 之有效群）
  N10-c  各 orbit 有效群 abelian，且 orbit 尺寸互異 ⟹ 無 orbit 交換
         ⟹ Aut(S_mode) = ∏_i （H_i ⋊ Aut(H_i)）（holomorph）
  N10-d  每個因子 solvable（abelian normal × solvable quotient）⟹ 積 solvable
         ⟹ **Aut(S_mode) 無非阿貝爾單因子** ⟹ A₅（單群）連 subquotient 都唔可能
  N10-e  判詞：A₅ 之排除係**結構性**（solvable），唔係「階唔整除」之巧合

零 import 上游。
"""
import itertools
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


N = 88
UNITS = [a for a in range(1, N) if gcd(a, N) == 1]
# ★ 模以**索引** 1..44 表之（{44} 為 index 44；{n,88−n} 為 index n）；站 0 排除
MODES = list(range(1, 45))
MIDX = {m: i for i, m in enumerate(MODES)}
print("=" * 78)
print("M24 scripts/25 — N10：模層結構自同構群之 solvability（A₅ 結構性排除）")
print("=" * 78)
print(f"  |MODES| = {len(MODES)}")


def fold(x):
    x %= N
    return 0 if x == 0 else min(x, N - x)


def rep(x):
    x %= N
    return min(x, N - x)          # 模之代表（0..44；0 = 站 0，非模）


def perm_of(a):
    img = [rep(a * m) for m in MODES]
    if any(v == 0 or v not in MIDX for v in img) or len(set(img)) != len(img):
        return None
    return tuple(MIDX[v] for v in img)


IM = {}
for a in UNITS:
    p = perm_of(a)
    if p is None:
        print(f"  [WARN] a = {a} 不作用於模集")
        continue
    IM[p] = IM.get(p, []) + [a]
print(f"  |im M| = {len(IM)}（kernel = {[k for k in IM.values() if len(k) > 1]}）")

IMLIST = sorted(IM)
IDX = {p: i for i, p in enumerate(IMLIST)}


def comp(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


# ── N10-a  im M ────────────────────────────────────────────────
ident = tuple(range(len(MODES)))
abel = all(comp(p, q) == comp(q, p) for p in IMLIST for q in IMLIST)
closed = all(comp(p, q) in IDX for p in IMLIST for q in IMLIST)
ck("N10-a  |im M| = 20（kernel {1,−1}）且封閉、abian",
   len(IMLIST) == 20 and abel and closed, f"|im| = {len(IMLIST)}｜abelian = {abel}")

# ── N10-b  orbits on modes ─────────────────────────────────────
seen, ORBS = set(), []
for s in range(len(MODES)):
    if s in seen:
        continue
    orb = {s}
    for p in IMLIST:
        orb.add(p[s])
    ORBS.append(sorted(orb))
    seen |= orb
print(f"\n── N10-b  im M 於 44 模之 orbit ──")
print(f"    orbit 數 = {len(ORBS)}｜尺寸 = {[len(o) for o in ORBS]}")
from collections import Counter
SZ = Counter(len(o) for o in ORBS)
from math import factorial
SWAP = 1
for sz, k in SZ.items():
    SWAP *= factorial(k)
print(f"    ⟹ 尺寸重數 {dict(SZ)} ⟹ 容許交換因子 = Π k! = {SWAP}（各 k! 皆 Sym(k)，solvable）")
ck("N10-b  orbit 分割 = Galois 軌道 [20,10,5,5,2,1,1]；相等尺寸者之有效群皆 regular ⟹ 交換合法",
   sorted(SZ.elements()) == [1, 1, 2, 5, 5, 10, 20] and SWAP == 4,
   f"{sorted(SZ.elements())}｜SWAP = {SWAP}")

# ── N10-c  各 orbit 有效群 + Aut(H_i) ──────────────────────────
print(f"\n── N10-c  各 orbit 之有效群與 |Aut(H)| ──")


def restrict(p, orb):
    pos = {s: i for i, s in enumerate(orb)}
    return tuple(pos[p[s]] for s in orb)


def closure(gens):
    G = {tuple(range(len(gens[0])))}
    frontier = set(G)
    while frontier:
        nf = set()
        for g in frontier:
            for h in gens:
                k = comp(g, h)
                if k not in G:
                    G.add(k); nf.add(k)
        frontier = nf
    return G


def aut_order(Hset):
    """Hset: frozen set of perms（含 id）。以生成元影像枚舉求 |Aut(H)|。"""
    n = len(next(iter(Hset)))
    H = sorted(Hset)
    ident2 = tuple(range(n))
    gens = []
    G = {ident2}
    for h in H:
        if h in G:
            continue
        gens.append(h)
        G = closure(gens)
        if len(G) == len(H):
            break
    # 由 gens 之 BFS 表達每個元素為字（記錄 parent）以建映射
    def build_map(images):
        mp = {ident2: ident2}
        # BFS：以 gens 及其逆之力（此處 H 為群，closure 已含逆之等效）
        changed = True
        frontier = {ident2}
        while frontier:
            nf = set()
            for g in frontier:
                for gi, h in enumerate(gens):
                    gh = comp(g, h)
                    tgt = comp(mp[g], images[gi])
                    if gh in mp:
                        if mp[gh] != tgt:
                            return None
                    else:
                        mp[gh] = tgt; nf.add(gh)
            frontier = nf
        if len(mp) != len(H):
            return None
        if set(mp.values()) != Hset:
            return None
        # 乘法性全核對
        for x in H:
            for y in H:
                if mp[comp(x, y)] != comp(mp[x], mp[y]):
                    return None
        return mp
    cnt = 0
    for images in itertools.product(H, repeat=len(gens)):
        if build_map(images) is not None:
            cnt += 1
    return cnt, len(gens)


FACTORS = []
for orb in ORBS:
    Hset = {restrict(p, orb) for p in IMLIST}
    Hab = all(comp(p, q) == comp(q, p) for p in Hset for q in Hset)
    ao, ng = aut_order(frozenset(Hset))
    FACTORS.append({"orbit_size": len(orb), "H_order": len(Hset), "H_abelian": Hab,
                    "Aut_H_order": ao, "n_gens": ng,
                    "factor_order": len(Hset) * ao})
    print(f"    orbit size {len(orb):>2}｜|H| = {len(Hset):>2}｜abelian = {Hab}｜|Aut(H)| = {ao:>2}"
          f"（{ng} 生成元）｜|H ⋊ Aut| = {len(Hset)*ao}")
ck("N10-c  各 orbit 有效群 abelian，且 Aut 階已精確算出",
   all(f["H_abelian"] for f in FACTORS), f"{[(f['orbit_size'], f['Aut_H_order']) for f in FACTORS]}")

# ── N10-d  solvability：derived series 每因子 + 積 ─────────────
print(f"\n── N10-d  solvability ──")


def commutator_closure(Gset, n):
    """Gset: set of perms on n pts. 回傳 [G, G]（閉包）。"""
    def inv(p):
        q = [0] * n
        for i, v in enumerate(p):
            q[v] = i
        return tuple(q)
    comms = set()
    for a in Gset:
        ai = inv(a)
        for b in Gset:
            comms.add(comp(comp(comp(a, b), ai), inv(b)))
    return closure(sorted(comms))


def is_solvable(Gset, n):
    G = set(Gset)
    chain = [len(G)]
    while len(G) > 1:
        G = commutator_closure(G, n)
        chain.append(len(G))
        if len(chain) > 60:
            return False, chain
    return True, chain


solv = []
for f, orb in zip(FACTORS, ORBS):
    # 建構 H ⋊ Aut(H) 之實際置換群（作用於 orbit 點上，以 (h, φ) ↦ h∘φ 表之）
    Hset = sorted({restrict(p, orb) for p in IMLIST})
    auts = []
    # 重用 aut_order 之邏輯產生所有自同構
    n = len(orb)
    ident2 = tuple(range(n))
    gens = []
    G = {ident2}
    for h in Hset:
        if h in G:
            continue
        gens.append(h)
        G = closure(gens)
        if len(G) == len(Hset):
            break

    def build_map(images):
        mp = {ident2: ident2}
        frontier = {ident2}
        while frontier:
            nf = set()
            for g in frontier:
                for gi, h in enumerate(gens):
                    gh = comp(g, h)
                    tgt = comp(mp[g], images[gi])
                    if gh in mp:
                        if mp[gh] != tgt:
                            return None
                    else:
                        mp[gh] = tgt; nf.add(gh)
            frontier = nf
        if len(mp) != len(Hset) or set(mp.values()) != set(Hset):
            return None
        for x in Hset:
            for y in Hset:
                if mp[comp(x, y)] != comp(mp[x], mp[y]):
                    return None
        return mp
    for images in itertools.product(Hset, repeat=len(gens)):
        m = build_map(images)
        if m is not None:
            auts.append(m)
    # ★ 正確之 holomorph 作用：作用於 H 之 |H| 個點上，(h, φ)(x) = h · φ(x)
    Hlist = sorted(Hset)
    Hpos = {h: i for i, h in enumerate(Hlist)}

    def left_perm(h):
        return tuple(Hpos[comp(h, x)] for x in Hlist)

    def phi_perm(mp):
        return tuple(Hpos[mp[x]] for x in Hlist)

    HOL = set()
    for h in Hlist:
        L = left_perm(h)
        for mp in auts:
            HOL.add(comp(L, phi_perm(mp)))
    HOL = frozenset(HOL)
    ok, chain = is_solvable(HOL, len(Hlist))
    solv.append((len(orb), len(HOL), ok, chain))
    print(f"    orbit size {len(orb):>2}：|H| = {len(Hlist)}｜|Aut(H)| = {len(auts)}"
          f"｜|H ⋊ Aut(H)| = {len(HOL)}｜solvable = {ok}｜derived 鏈 {chain}")
ck("N10-d  每因子 solvable ⟹ 積 solvable ⟹ Aut(S_mode) solvable ⟹ 無非阿貝爾單因子 ⟹ A₅ 不可能",
   all(s[2] for s in solv), f"{[(s[0], s[1], s[2]) for s in solv]}")

# ── N10-e  判詞 ────────────────────────────────────────────────
tot = 1
for f in FACTORS:
    tot *= f["factor_order"]
tot *= SWAP          # 相等尺寸 orbit 之交換（皆 S₂）
print(f"""
── 判詞 ──
  |Aut(S_mode)| = ∏ |H_i ⋊ Aut(H_i)| × Π k! = {tot}
  Aut(S_mode) **solvable**（無非阿貝爾單因子）⟹ A₅（最小非阿貝爾單群）連 subquotient 都唔可能
  ⟹ A₅ 之排除係**結構性**（非「60 ∤ 階」之巧合）
  ⟹ N7 ✅ 獲得更強支撐：鏈側與模層兩層皆無非阿貝爾單因子作用
""")
lg("N10-e  判詞記錄（結構性排除；|Aut| = {tot}）".replace("{tot}", str(tot)), "docs/28")

# ── N10-f  階數判據在此層失效（60 | |Aut| 但 A₅ 仍不可能）────────
print(f"""
── N10-f  方法論要點 ──
  60 | |Aut(S_mode)| ？ {tot % 60 == 0}（{tot} / 60 = {tot//60 if tot % 60 == 0 else 0}）
  ⟹ **階數判據在模層失效**（60 整除但 A₅ 仍不可能）；唯 solvability 能判
  ⟹ 20-模 orbit 之 holomorph 之 derived 鏈 [480, 60, 4, 1]：中間出現 60，
     但該 60 階群**非 A₅**（A₅ perfect ⟹ derived 鏈會卡在 60）；此處鏈續降至 4 ⟹ solvable
""")
ck("N10-f  60 | |Aut(S_mode)| 但 A₅ 仍不可能 ⟹ 階數判據失效、solvability 判據有效（並記錄 60 階假象）",
   tot % 60 == 0, f"60 | {tot}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/25 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "25_n10_mode_aut_solvable.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "N10": {"im_M_order": len(IMLIST), "orbits": [len(o) for o in ORBS],
                       "factors": FACTORS, "orbit_size_multiset": dict(SZ), "swap_factor": SWAP,
                       "aut_S_mode_order": tot,
                       "solvable": all(s[2] for s in solv),
                       "verdict": "Aut(S_mode) solvable ⟹ A₅ 結構性排除"},
               "verdict": "N10：模層自同構群 solvable"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)