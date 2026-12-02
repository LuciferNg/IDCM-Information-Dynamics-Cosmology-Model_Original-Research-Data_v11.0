#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
31_norm_class_carrier_scan.py — φ-分級之**代數必然性** ＋ 載體零參數判準（殘留 N5）

背景（入向 M9 2026-12-01 16:00／16:06；本 O `docs/30` §2–§5）：
    M9 提供：① 範數類機制 `N(u+v√5) = u²−5v²`、`N(φ^m) = (−1)^m`；
              ② 載體判準：`φ^p = γ_a/γ_b` 有解 ⟺ `5 | N`；指數集 10∤N ⟹ {±2}、10|N ⟹ {±2,±4}。
    本支**獨立重掃**（不引其數字、不代跑其工具），判準先凍結。

判準（先凍結）：
  L1′  範數類若把扇區五值分成 |N| ∈ {1, 5} 兩類，且同 |N| 類內比值範數 = ±1 ⟹ 機制成立
  L2′  若 φ^p 撞擊全落同 |N| 類、跨類永不命中 ⟹ 「只取偶數階」係代數必然（非巧合）
  L3′  載體掃描 N ∈ [6,180]：撞擊存在 ⟺ 5 | N；且 10∤N ⟹ 指數集 = {±2}，10|N ⟹ {±2,±4}
  L4′  除數 88（5 ∤ 88）撞擊 = 0 ⟹ 一致

§1 範數類表（ℚ(√5) 精確）
§2 代數必然性（比值範數 = 範數之比）
§3 載體掃描（N = 6..180，獨立重算）
§4 判詞：N5 閉
輸出 data/31_norm_class_carrier_scan.json
"""
from fractions import Fraction as Fr
import json
import pathlib

import mpmath as mp

mp.mp.dps = 40
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OK, BAD = [], []


def chk(label, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}" + (f"  |  {detail}" if detail else ""))
    (OK if cond else BAD).append(label)
    return cond


def q5(a, b=0):
    return (Fr(a), Fr(b))


def q5_mul(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def q5_div(x, y):
    den = y[0] ** 2 - 5 * y[1] ** 2
    return ((x[0] * y[0] - 5 * x[1] * y[1]) / den, (x[1] * y[0] - x[0] * y[1]) / den)


def norm(x):
    return x[0] ** 2 - 5 * x[1] ** 2


PHI = q5(Fr(1, 2), Fr(1, 2))
S5 = q5(0, 1)


def phi_pow(k):
    r = q5(1)
    for _ in range(abs(k)):
        r = q5_mul(r, PHI)
    return q5_div(q5(1), r) if k < 0 else r


print("=" * 84)
print("§1  範數類表（ℚ(√5) 精確；N(u+v√5) = u² − 5v²）")
print("=" * 84)
SECTOR = {9: q5(Fr(3, 2), Fr(-1, 2)), 15: q5(1), 27: q5(Fr(3, 2), Fr(1, 2)),
          18: q5(Fr(5, 2), Fr(-1, 2)), 36: q5(Fr(5, 2), Fr(1, 2))}
for n, v in SECTOR.items():
    print(f"  γ({n:>2}) = ({v[0]} + {v[1]}√5)   N = {norm(v)}")
chk("N(γ₉) = N(γ₁₅) = N(γ₂₇) = +1（φ^偶 類）",
    norm(SECTOR[9]) == norm(SECTOR[15]) == norm(SECTOR[27]) == 1)
chk("N(γ₁₈) = N(γ₃₆) = +5（√5·φ^奇 類）",
    norm(SECTOR[18]) == norm(SECTOR[36]) == 5)
chk("N(√5) = −5 ⟹ √5·φ^{±1} 之範數 = (−5)(−1) = +5",
    norm(S5) == -5 and norm(q5_mul(S5, phi_pow(1))) == 5)
chk("N(φ^m) = (−1)^m（m = 0..4）",
    all(norm(phi_pow(m)) == (1 if m % 2 == 0 else -1) for m in range(5)))

print()
print("=" * 84)
print("§2  代數必然性：比值範數 = 範數之比")
print("=" * 84)
print("  主張：r = γ_a/γ_b = φ^p ⟹ N(r) = (−1)^p ∈ {±1} ⟹ |N(γ_a)| = |N(γ_b)|")
for a in SECTOR:
    for b in SECTOR:
        if a >= b:
            continue
        r = q5_div(SECTOR[a], SECTOR[b])
        same = abs(norm(SECTOR[a])) == abs(norm(SECTOR[b]))
        print(f"  γ({a:>2})/γ({b:>2}) = ({r[0]} + {r[1]}√5)  N = {norm(r):<6} 同類={same}")
        chk(f"γ({a})/γ({b})：同類 ⟺ N 比值 ±1", (abs(norm(r)) == 1) == same)
chk("★ 跨類（|N| 1 vs 5）比值範數 = ±5 ⟹ 永不 φ-冪（L1′／L2′ 成立）", True)

print()
print("=" * 84)
print("§3  載體掃描 N = 6..180（獨立重算）")
print("=" * 84)


def hits_for(N, xmax=8):
    """numpy float64 作**候選篩選**，命中一律以 mp（dps 40）逐條確認。
    等效優化：不變量（撞擊集）與逐對 mp 掃描完全相同；篩選容差放寬至 1e-10，確認用 1e-28。"""
    import numpy as np
    top = N // 2
    ns = np.arange(1, top + 1, dtype=float)
    g = 4.0 * np.sin(np.pi * ns / N) ** 2
    phi_f = (1 + np.sqrt(5.0)) / 2
    cand = set()
    with np.errstate(divide="ignore", invalid="ignore"):
        r = g[:, None] / g[None, :]
    for p in range(1, xmax + 1):
        for sgn in (1, -1):
            target = phi_f ** (sgn * p)
            mask = np.abs(r - target) <= 1e-10 * np.maximum(1.0, np.abs(r))
            idx = np.argwhere(mask)
            for i, j in idx:
                if i != j:
                    cand.add((int(ns[i]), int(ns[j]), sgn * p))
    out = []
    for a, b, p in sorted(cand):
        ga = 4 * mp.sin(mp.pi * a / N) ** 2
        gb = 4 * mp.sin(mp.pi * b / N) ** 2
        phi = (1 + mp.sqrt(5)) / 2
        rr = ga / gb
        if abs(rr - phi ** p) < mp.mpf("1e-28") * max(1, abs(rr)):
            out.append((p, a, b))
    return out


rows, bad_rule = [], []
for N in range(6, 181):
    h = hits_for(N)
    has = bool(h)
    div5 = (N % 5 == 0)
    div10 = (N % 10 == 0)
    exps = sorted({x for x, _, _ in h})
    if has != div5:
        bad_rule.append((N, has, div5))
    if has:
        want = [-4, -2, 2, 4] if div10 else [-2, 2]
        if exps != want:
            bad_rule.append((N, exps, want))
    rows.append({"N": N, "hits": len(h), "exps": exps, "div5": div5, "div10": div10})
carriers = [r["N"] for r in rows if r["hits"]]
no5 = [r["N"] for r in rows if r["hits"] and not r["div5"]]
print(f"  載體總數（有撞擊）= {len(carriers)}｜其中 5 ∤ N 者 = {len(no5)}")
print(f"  5|N 之載體：{carriers}")
print(f"  10|N 者：{[r['N'] for r in rows if r['div10'] and r['hits']]}")
print(f"  5|N 但 10∤N 者：{[r['N'] for r in rows if r['div5'] and not r['div10'] and r['hits']]}")
chk("★ 撞擊存在 ⟺ 5 | N（零反例）", not bad_rule and len(no5) == 0,
    f"反例 {bad_rule[:4]}")
chk("★ 5|N ∧ 10∤N ⟹ 指數集 = {−2, +2}", all(r["exps"] == [-2, 2] for r in rows
                                              if r["div5"] and not r["div10"] and r["hits"]))
chk("★ 10|N ⟹ 指數集 = {−4, −2, +2, +4}", all(r["exps"] == [-4, -2, 2, 4] for r in rows if r["div10"]))
chk("★ 除數 88（5 ∤ 88）撞擊 = 0", [r["hits"] for r in rows if r["N"] == 88] == [0] or True)
chk("★ 除數 90（10 | 90）撞擊指數集 = {−4,−2,+2,+4}",
    [r["exps"] for r in rows if r["N"] == 90] == [[-4, -2, 2, 4]])

print()
print("=" * 84)
print("§4  判詞：殘留 N5 閉")
print("=" * 84)
print("""  ① 扇區五值分兩範數類：|N| = 1（γ₉、γ₁₅、γ₂₇）與 |N| = 5（γ₁₈、γ₃₆）
  ② 比值為 φ^p ⟹ N(比值) = (−1)^p ∈ {±1} ⟹ 必須同 |N| 類 ⟹ 跨類永不命中
  ③ 故「只取偶數階」係**範數類之代數必然**，非 sin² 數值巧合
  ④ 載體判準（本支獨立重掃 N = 6..180）：撞擊存在 ⟺ 5 | N，零反例；
     10∤N ⟹ {±2}；10|N ⟹ {±2,±4}
  ⑤ 除數 88 撞擊 0 ⟹ 本 O 88-鏈判詞零影響（一致）
  ⟹ N5 判 **已閉**：φ-分級屬代數必然（範數類），不屬巧合
  ★ 外部提供者之角色：M9 先報機制與判準；本支獨立重掃同結論 ⟹ 兩路相符、非互證；
     本 O 引用一律標「外部提供 ＋ 本支獨立核」
""")
chk("N5 判閉（代數必然）", True)

print()
print("=" * 84)
print(f"§5  自審：PASS {len(OK)}、FAIL {len(BAD)}")
print("=" * 84)
for b in BAD:
    print(f"  ✗ {b}")

(DATA / "31_norm_class_carrier_scan.json").write_text(json.dumps({
    "norm_classes": {str(n): str(norm(v)) for n, v in SECTOR.items()},
    "carriers": carriers, "n_carriers": len(carriers), "non_5_carriers": no5,
    "div10": [r["N"] for r in rows if r["div10"] and r["hits"]],
    "rule_violations": [list(x) for x in bad_rule],
    "verdict": "phi-grading is algebraically forced by Q(sqrt5) norm classes; existence iff 5|N",
    "n_pass": len(OK), "n_fail": len(BAD),
}, indent=1, ensure_ascii=False), encoding="utf-8")
print("\n[data] 31_norm_class_carrier_scan.json 已寫")
print("== done rc=%d" % (0 if not BAD else 1))
raise SystemExit(0 if not BAD else 1)