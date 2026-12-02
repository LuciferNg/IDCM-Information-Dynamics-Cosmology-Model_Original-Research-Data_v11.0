#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
probes_m15/hom_a5_s5.py — 獨立核 |Hom(A₅, S_k)|（M16 → M18 裁決之關鍵數字）

背景：M16 之 docs/11 裁決（register M16→M18，2026-11-21 23:47）載
      「|Hom(A₅,S_k)| = 1（k = 1..4）；k = 5 → 121」。
      本 O（M15）在回執前獨立重算，不引用 M16 輸出。

方法（純 Python，無外部套件）：
  A₅ = ⟨a, b | a⁵ = b² = (ab)³ = 1⟩（von Dyck 表現），a = (12345)、b = (12)(34)
  同態由 (x, y) = (φ(a), φ(b)) 完全決定 ⟹ |Hom(A₅, A₅)| = #{(x,y) : x⁵ = y² = (xy)³ = 1}
  再用閉包 check 篩「生成整個 A₅」⟹ 即同構 ⟹ |Aut(A₅)|
  A₅ 單 ⟹ 任何 φ: A₅ → S_k 之像 ∈ {1, A₅}；A₅ ≤ S_k ⟺ 60 | k!（k ≤ 4 皆否）
  ⟹ |Hom(A₅,S_k)| = 1（k ≤ 4）；|Hom(A₅,S₅)| = 1（平凡）+ |Aut(A₅)|（唯一階 60 子群，index 2 ⟹ 正規）

輸出：stdout（同時由 driver 或手動重定向落 data/probe_hom_a5_s5.log）
自審：全部 chk 必須 PASS；exit 1 若有 FAIL。
"""
import itertools
import sys

N = 5
PERMS = list(itertools.permutations(range(N)))
E = tuple(range(N))
OK, BAD = [], []


def chk(label, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}" + (f"  |  {detail}" if detail else ""))
    (OK if cond else BAD).append(label)
    return cond


def compose(p, q):
    return tuple(p[q[i]] for i in range(len(q)))


def order(p):
    q, k = p, 1
    while q != E:
        q = compose(q, p)
        k += 1
    return k


def closure(gens):
    S, frontier = {E}, [E]
    while frontier:
        nxt = []
        for x in frontier:
            for g in gens:
                y = compose(x, g)
                if y not in S:
                    S.add(y)
                    nxt.append(y)
        frontier = nxt
    return S


A5 = [p for p in PERMS
      if sum(1 for i in range(N) for j in range(i + 1, N) if p[i] > p[j]) % 2 == 0]
a = (1, 2, 3, 4, 0)          # (12345)
b = (1, 0, 3, 2, 4)          # (12)(34)

print("=" * 78)
print("A-1  A₅ 建構")
print("=" * 78)
chk("|A₅| = 60（偶置換 5!/2）", len(A5) == 60)
chk("a = (12345) 在 A₅ 且階 5", a in A5 and order(a) == 5, f"ord = {order(a)}")
chk("b = (12)(34) 在 A₅ 且階 2", b in A5 and order(b) == 2, f"ord = {order(b)}")
chk("⟨a,b⟩ = A₅（生成）", len(closure([a, b])) == 60)

print()
print("=" * 78)
print("A-2  von Dyck 關係相容對 ⟹ |Hom(A₅,A₅)| 與 |Aut(A₅)|")
print("=" * 78)
n_rel = n_surj = 0
for x in A5:
    if order(x) != 5:
        continue
    for y in A5:
        if order(y) != 2:
            continue
        if order(compose(x, y)) != 3:
            continue
        n_rel += 1
        if len(closure([x, y])) == 60:
            n_surj += 1
print(f"  關係相容對 = {n_rel}｜其中生成 A₅ = {n_surj}")
chk("|Hom(A₅,A₅)| = 120（= |Aut(A₅)|；Aut(A₅) ≅ S₅）", n_rel == 120 and n_surj == 120)

print()
print("=" * 78)
print("A-3  入 S_k 之總數")
print("=" * 78)
for k in range(1, 6):
    fact = 1
    for i in range(2, k + 1):
        fact *= i
    has_a5 = (fact % 60 == 0)
    hom = 1 + (n_surj if has_a5 else 0)
    print(f"  k = {k}: k! = {fact:>4d}｜60 | k! ? {has_a5}｜|Hom(A₅,S_{k})| = {hom}")
_facts = {}
_f = 1
for _k in range(1, 6):
    _f *= _k
    _facts[_k] = _f
_homs = {_k: 1 + (n_surj if _facts[_k] % 60 == 0 else 0) for _k in _facts}
chk("k ≤ 4：無 A₅ 子群（60 ∤ k!）⟹ 只有平凡同態 ⟹ |Hom| = 1",
    all(_homs[_k] == 1 for _k in (1, 2, 3, 4)) and all(_facts[_k] % 60 != 0 for _k in (1, 2, 3, 4)),
    f"homs = {_homs}")
chk("★ k = 5：|Hom(A₅,S₅)| = 1 + 120 = 121（與 M16 裁決數字一致）", 1 + n_surj == 121)

print()
print("=" * 78)
print(f"自審：PASS {len(OK)}、FAIL {len(BAD)}")
print("=" * 78)
for x in BAD:
    print(f"  ✗ {x}")
sys.exit(0 if not BAD else 1)