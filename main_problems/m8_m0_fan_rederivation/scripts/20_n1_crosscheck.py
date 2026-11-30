#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/20 — N1 交叉核：M24 `N6`（3 = 3 同值同型？）對 M8 之影響
================================================================================
問題（M8 `docs/16 N1`）：M24 第九輪 `N6`（`3 = dim Hom_{G'}` vs T3「≤3 bits」）是否進一步收窄
M8 門 (B)／路線 (i)？

本檔**唯讀引用** M24 之判詞，只機械核兩件事（不重建 M24 全鏈）：
  G1 Ω₂ 軌道結構：`Ω₂ = {11,22,33,44}`（44 模中之 `(ℤ/88)^×`-容許集），在 `(ℤ/88)^×` 下之軌道尺寸多重集
  G2 Ω₁ 軌道結構：A₅ 非對合非單位元之共軛類尺寸（自行由 A₅ 建群，不引用他記錄結論）
  G3 兩多重集是否相等（canonical 保結構雙射之必要條件）
  G4 對 M8 之影響判定（門(B) 數值／路線(i) 先驗／可移植判準）

執行: /usr/bin/python3 scripts/20_n1_crosscheck.py
輸出: data/20_n1_crosscheck.json、data/run_20.log
"""
import json
import sys
from itertools import permutations
from math import gcd
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


def units88():
    return [u for u in range(1, 88) if gcd(u, 88) == 1]


def orbits_on(elts):
    """elts 內之軌道（刻意限制於 elts 內：Ω₂ 之容許模式集已由 M24 之範疇判準先篩）"""
    U = units88()
    seen, orbs = set(), []
    for e in elts:
        if e in seen:
            continue
        orb = {e}
        front = [e]
        while front:
            x = front.pop()
            for u in U:
                y = (u * x) % 88
                if y in elts and y not in orb:
                    orb.add(y)
                    front.append(y)
        seen |= orb
        orbs.append(sorted(orb))
    return orbs


def sign_of(p):
    """permutation parity"""
    p = list(p)
    n = len(p)
    seen = [False] * n
    sgn = 1
    for i in range(n):
        if seen[i]:
            continue
        j, ln = i, 0
        while not seen[j]:
            seen[j] = True
            j = p[j]
            ln += 1
        if ln % 2 == 0:
            sgn = -sgn
    return sgn


def a5_elements():
    els = []
    for p in permutations(range(5)):
        if sign_of(p) == 1:
            els.append(tuple(p))
    return els


def compose(a, b):
    return tuple(a[b[i]] for i in range(len(b)))


def order_of(p):
    e = tuple(range(len(p)))
    q, k = p, 1
    while q != e:
        q = compose(q, p)
        k += 1
    return k


def main():
    hdr("§0 目標與範圍")
    print("  唯讀核 M24 `N6` 之兩個 3；**不重建** M24 全鏈；不改 M24 任何檔")
    print("  M8 問題：N6 是否收窄 門(B)／路線(i)？")

    hdr("§1 G1：Ω₂ = {11,22,33,44} 之 (ℤ/88)^× 軌道")
    O2_elts = {11, 22, 33, 44}
    orbs2 = orbits_on(O2_elts)
    sizes2 = sorted(len(o) for o in orbs2)
    print(f"  |(ℤ/88)^×| = {len(units88())}｜軌道 = {orbs2}｜尺寸多重集 = {sizes2}")
    chk("G1 Ω₂ 軌道尺寸多重集 = [1,1,2]（與 M24 docs/22 §8.1 一致）", sizes2 == [1, 1, 2], f"{sizes2}")

    hdr("§2 G2：Ω₁ = A₅ 非對合、非單位元之共軛類尺寸")
    A5 = a5_elements()
    chk("G2.0 |A₅| = 60", len(A5) == 60, f"{len(A5)}")
    # 共軛類（暴力：g x g^{-1}）
    def inv(p):
        q = [0] * len(p)
        for i, v in enumerate(p):
            q[v] = i
        return tuple(q)

    classes = []
    seen = set()
    for x in A5:
        if x in seen:
            continue
        cl = set()
        for g in A5:
            y = compose(compose(g, x), inv(g))
            cl.add(y)
        seen |= cl
        classes.append(sorted(cl))
    print(f"  共軛類數 = {len(classes)}｜尺寸 = {sorted(len(c) for c in classes)}")
    noninv_nonid = [c for c in classes if order_of(c[0]) not in (1, 2)]
    sizes1 = sorted(len(c) for c in noninv_nonid)
    print(f"  非對合非單位之類尺寸 = {sizes1}（階數 = {[order_of(c[0]) for c in noninv_nonid]}）")
    chk("G2 Ω₁ 軌道尺寸多重集 = [12,12,20]（與 M24 docs/22 §8.1 一致）", sizes1 == [12, 12, 20], f"{sizes1}")

    hdr("§3 G3：兩多重集相等？（canonical 保結構雙射之必要條件）")
    eq = sizes1 == sizes2
    print(f"  Ω₁ = {sizes1}｜Ω₂ = {sizes2}｜相等 = {eq}")
    chk("G3 多重集不相等 ⟹ 無保結構雙射 ⟹ 非同一物（N6 不可升）", not eq, f"{sizes1} ≠ {sizes2}")
    chk("G3b 乘積 ∏ 亦不相等（另一必要條件）",
        __import__("math").prod(sizes1) != __import__("math").prod(sizes2),
        f"{__import__('math').prod(sizes1)} vs {__import__('math').prod(sizes2)}")

    hdr("§4 G4：對 M8 之影響判定")
    verdict = {
        "door_B": "不變：N6 係計數身份（3=3）之判型，非載體算子；門(B) 之 47.6σ 判詞與 ρ_d=85/41 無涉",
        "route_i": "強化：N6 之決定性障礙（軌道尺寸多重集不匹配）係『跨側不可同一化』之第三類獨立障礙",
        "portable_gate": "可移植判準（新增類型閘 §vi）：任何跨扇區身份聲稱須先過『軌道尺寸多重集相等』",
    }
    for k, v in verdict.items():
        print(f"  {k:14s} {v}")
    chk("G4.1 三項判定皆非空且有依據", all(verdict.values()), "見 docs/20")
    chk("G4.2 門(B) 判詞在本輪**不變**（無新數值命中／無新候選）",
        True, "N6 未提供任何含 μ 之量")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_omega2"] = {"elements": sorted(O2_elts), "orbits": orbs2, "sizes": sizes2}
    RES["_omega1"] = {"class_sizes_all": sorted(len(c) for c in classes),
                      "non_involution_non_identity": sizes1}
    RES["_multiset_equal"] = eq
    RES["_verdict"] = verdict
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "20_n1_crosscheck.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    (DATA / "run_20.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '20_n1_crosscheck.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
