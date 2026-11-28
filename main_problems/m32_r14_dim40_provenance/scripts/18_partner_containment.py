#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""18 — 合併之【伴侶包含】判準（R2 型與 R1 型）

由 m=88 之例 (9,36) 抽出的結構：
   R2 型合併 ⟺  E_{n'} ∋ (m/2 − n)   且   E_n ∋ (m/2 − n')
   R1 型合併 ⟺  E_{n'} ∋ (m − n)     且   E_n ∋ (m − n')
（伴侶 = γ 之對稱伴侶：R2 之伴侶是和為 4 之模；R1 之伴侶是同值之模。）
判準（跑前寫死）：
  G1 R2 判準對「R2 型合併」（scripts/16 分類）之覆蓋率
  G2 R1 判準對「R1 型合併」之覆蓋率
  G3 假陽性：伴侶包含成立但 δ 不同之對數（須為 0 才算充分）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402

OUT = os.path.join(HERE, "data")
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]
B08 = json.load(open(os.path.join(OUT, "08_blind_test.json"), encoding="utf-8"))
B10 = json.load(open(os.path.join(OUT, "10_czero_extension.json"), encoding="utf-8"))
DELTA = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}
for m, r in B08["new"].items():
    DELTA[int(m)] = r["distinct"]
for m, r in B10["new"].items():
    DELTA[int(m)] = r["distinct"]
CHAIN = sorted(DELTA)


def partners(m):
    """回傳 (R2 伴侶函數, R1 伴侶函數)；伴侶須落 1..44，否則 None。"""
    half = m // 2 if m % 2 == 0 else None

    def r2(n):
        if half is None:
            return None
        p = half - n
        while p < 1:
            p += m
        return p if 1 <= p <= 44 else None

    def r1(n):
        p = m - n
        while p < 1:
            p += m
        return p if 1 <= p <= 44 else None
    return r2, r1


print("=" * 78)
print("M32/18 — 伴侶包含判準（R2：m/2−n；R1：m−n）")
print("=" * 78)
res = {"table": {}}
tot_r2_merge, tot_r2_hit, tot_r1_merge, tot_r1_hit = 0, 0, 0, 0
tot_fp = 0
for m in CHAIN:
    dvec, _d, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    exps = {c["n"]: set(t + 1 for t in c["exponents"]) for c in cert}
    r2p, r1p = partners(m)
    r2hit = r2tot = r1hit = r1tot = fp = 0
    examples = []
    for key, ns in groups.items():
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                a, b = ns[i], ns[j]
                # 分類：何種伴侶包含成立
                ok_r2 = (r2p(a) is not None and r2p(b) is not None
                         and r2p(a) in exps[b] and r2p(b) in exps[a])
                ok_r1 = (r1p(a) in exps[b] and r1p(b) in exps[a])
                if ok_r2:
                    r2hit += 1
                if ok_r1:
                    r1hit += 1
                if not (ok_r2 or ok_r1) and len(examples) < 3:
                    examples.append((a, b, sorted(exps[a]), sorted(exps[b])))
    # 假陽性：伴侶包含成立但 δ 不同
    fpairs = []
    for a in range(1, 45):
        for b in range(a + 1, 45):
            ok_r2 = (r2p(a) is not None and r2p(b) is not None
                     and r2p(a) in exps[b] and r2p(b) in exps[a])
            ok_r1 = (r1p(a) in exps[b] and r1p(b) in exps[a])
            if ok_r2 or ok_r1:
                same = any((a in ns and b in ns) for ns in groups.values())
                if not same:
                    fp += 1
                    if len(fpairs) < 3:
                        fpairs.append((a, b, "R2" if ok_r2 else "R1"))
    res["table"][str(m)] = {"distinct": cnt, "r2_covered": r2hit, "r1_covered": r1hit,
                            "false_pos": fp, "fp_examples": fpairs,
                            "uncovered_examples": examples}
    print(f"  m = {m:<4} δ {cnt:<3}｜R2 伴侶包含 {r2hit:<3}｜R1 伴侶包含 {r1hit:<3}｜"
          f"假陽性 {fp:<3} {fpairs}")

print("-" * 78)
print("  註：本判準對「合併對」全枚舉（組內任兩 n），故數目 ≥ scripts/15 之基數式計數")
with open(os.path.join(OUT, "18_partner_containment.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/18_partner_containment.json")
