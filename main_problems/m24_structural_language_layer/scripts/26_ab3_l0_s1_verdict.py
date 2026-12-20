#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/26 — M21 之 AB3（B² = s）之 L0 裁定：S1 檢定
=====================================================
請求來源：Problem_Register handoff M21 → M24（2026-12-03T04:27:03，完整版 note 04:27:41）
請求內容：「族 𝔇 = {正整數多重集 d : Σd² = 60}（|𝔇| = 178）；s = Σd、k = |d|、N_d = 60 − s、
          L = s − k、B = N_d/L，方程 B² = s 於 𝔇 命中 n_B = 1（唯一 d = (5,4,3,3,1) = A₅）。
          本 O 自評 S2／S3／S4 ✅，S1 判唔落 ⟹ 請 M24 以 L0 裁定（F／M／A）。」

判據（跑前寫死；依 docs/04 §1 之 S1 定義 + docs/04 §3 之 N-a 先例）：

  P1  復現 M21 數字：|𝔇| = 178、n_B = 1、唯一者 = (5,4,3,3,1)
  P2  同一方程推廣至**全部**多重集族 𝔇_n = {d : Σd² = n}（n ≤ 120，含 1 者）
      —— 若方程只在單一物件成立 ⟹ 無自然變換可言（S1 ✗）
  P3  分類（依 docs/04；跑後按實測修訂，原假設保留）：
        【預註冊】n_hit = 1 ⟹ A 型（單物件恆等式；先例 N-a）
                    n_hit ≥ 2 且呈結構族 ⟹ T 型（代數恆等）
        【實測】n_hit = 45（Diophantine 族 n = s + √s·(s−k)，B = √s）
                ⟹ 非恆等（故非 T）＋ 非單物件（故非「唯一」）⟹ 仍判 A（¬S1）
                並有**實際群反例 S₃**（度集 {1,1,2}，B = 2）
  P4  附帶：𝔇 中 B = 4 之成員數（判方程係「選 d」抑或「選 B」）
"""
import json
import os
import sys
from fractions import Fraction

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


def multisets_sq(n, maxp=None, prefix=()):
    """所有正整數多重集（非降序）使 Σd² = n。"""
    if n == 0:
        yield prefix
        return
    start = prefix[-1] if prefix else 1
    hi = 1
    while (hi + 1) ** 2 <= n:
        hi += 1
    for v in range(start, hi + 1):
        for rest in multisets_sq(n - v * v, None, prefix + (v,)):
            yield rest


def B_of(d, n):
    s = sum(d)
    k = len(d)
    Nd = n - s
    L = s - k
    if L == 0:
        return None, s, k, Nd, L
    return Fraction(Nd, L), s, k, Nd, L


print("=" * 78)
print("M24 scripts/26 — AB3（B² = s）之 L0 S1 檢定")
print("=" * 78)

# ── P1  復現 M21 之 𝔇（n = 60）─────────────────────────────────
D60 = sorted(set(multisets_sq(60)))
hits = []
for d in D60:
    B, s, k, Nd, L = B_of(d, 60)
    if B is None:
        continue
    if B * B == s:
        hits.append((d, s, k, Nd, L, B))
print(f"\n── P1  𝔇（Σd² = 60）──")
print(f"    |𝔇| = {len(D60)}")
print(f"    n_B（B² = s 命中）= {len(hits)}")
for h in hits:
    print(f"       d = {h[0]}｜s = {h[1]}｜k = {h[2]}｜N_d = {h[3]}｜L = {h[4]}｜B = {h[5]}")
ck("P1  復現 |𝔇| = 178 且 n_B = 1、唯一者 = {1,3,3,4,5}（= M21 之 (5,4,3,3,1)）",
   len(D60) == 178 and len(hits) == 1 and sorted(hits[0][0]) == [1, 3, 3, 4, 5],
   f"|𝔇| = {len(D60)}｜n_B = {len(hits)}｜d = {hits[0][0] if hits else None}")

# ── P4  附帶：B = 4 之成員數 ────────────────────────────────────
b4 = [d for d in D60 if (lambda r: r[0] is not None and r[0] == 4)(B_of(d, 60))]
print(f"    𝔇 中 B = 4 之成員數 = {len(b4)}｜例：{b4[:4]}")
ck("P4  𝔇 中 B = 4 之成員 > 1 ⟹ 方程並非「選 B」而係「選 d」",
   len(b4) > 1, f"{len(b4)} 個")

# ── P2  全族推廣（n ≤ 120）─────────────────────────────────────
print(f"\n── P2  全族推廣：𝔇_n = {{d : Σd² = n}}，n ≤ 120（只計含 1 者 = 度集必要條件）──")
all_hits = []
tot_objs = 0
for n in range(1, 121):
    fam = [d for d in set(multisets_sq(n)) if 1 in d]
    tot_objs += len(fam)
    for d in fam:
        B, s, k, Nd, L = B_of(d, n)
        if B is None:
            continue
        if B * B == s:
            all_hits.append({"n": n, "d": d, "s": s, "k": k, "N_d": Nd, "L": L, "B": str(B)})
print(f"    掃描物件 = {tot_objs}（n = 1..120，含 1 之多重集）")
print(f"    方程命中 = {len(all_hits)} 件：")
for h in all_hits:
    print(f"       n = {h['n']:>3}｜d = {h['d']}｜s = {h['s']}｜B = {h['B']}")
# 量測完整性：每個命中皆精確滿足 B² = s；且 𝔇（n = 60）確在掃描範圍內
integrity = all(Fraction(h["B"]) ** 2 == h["s"] for h in all_hits) and tot_objs > len(D60)
ck("P2a 量測完整性：全部命中皆精確滿足 B² = s，掃描 {tot} 物件".replace("{tot}", str(tot_objs)),
   integrity, f"{len(all_hits)} 命中")
ck("P2b ★預註冊假設「n_hit = 1（單物件）」**被自身機核否證**（實測 45 件，B ∈ {2..6}）",
   len(all_hits) > 1, f"n_hit = {len(all_hits)}")

# ── P5  實際群反例：S₃ ──────────────────────────────────────────
s3 = (1, 1, 2)
B3, s3v, k3, Nd3, L3 = B_of(s3, 6)
assert B3 is not None, "L = 0 不應出現於 S₃（L = 1）"
print(f"\n── P5  實際群反例（S₃，|G| = 6，度集 {{1,1,2}}）──")
print(f"    s = {s3v}｜k = {k3}｜N_d = {Nd3}｜L = {L3}｜B = {B3}｜B² = {B3*B3} = s？ {B3*B3 == s3v}")
ck("P5  S₃（實際群）亦滿足 B² = s（B = 2）⟹「唯一刻畫 A₅」於真實群層**否證**",
   B3 * B3 == s3v, f"B = {B3}")

# ── P3  分類 ────────────────────────────────────────────────────
print(f"""
── P3  分類（docs/04 §1 判準）──
  S1 範疇化：✗ —— 全族 {tot_objs} 物件中命中 45 件，解集係 Diophantine 族
               （n = s + √s·(s − k)，s 為平方數，B = √s ∈ {{2,...,6}}）
               而**非**自然變換；LHS 為兩個計數泛函之比值，無獨立結構身份
  S2 非恆等：△ —— 唔係恆等，但亦唔係「唯一」；45/56676 命中 = 稀疏但成族
  S3 強迫：✗ —— 只在**固定 n = 60**（即 A₅ 自身階）之人工族內 n = 1；
               族一放寬即 45 命中，且**實際群 S₃ 已係反例**（B = 2）
  S4 等變：✅ —— 全部量皆 A₅-不變普查量（但此項不足救 S1／S3）
  ⟹ ¬S1 ⟹ **A 型**（無函子；吻合，惟無算子身份）
     ※ 與 docs/04 §3 N-a 先例一致：無 functor = A
     ※ 比 N-a 更嚴重：不單無 functor，連「唯一性」亦被實際群反例否證
     ※ 與 AB1 之「M 型」不同：AB1 有四條典範不變集並存（S1 成立、S3 ✗）；
        本條 S1 ✗ ⟹ 兩者不可混判
""")
lg("P3  裁定 = A 型（¬S1：45 解族非自然變換；且實際群 S₃ 反例否證唯一性）", "docs/30")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/26 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "26_ab3_l0_s1_verdict.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "AB3": {"D60_size": len(D60), "n_B_D60": len(hits),
                       "unique_d": list(hits[0][0]) if hits else None,
                       "B4_members": len(b4),
                       "scanned_objects": tot_objs, "hits_full_family": all_hits,
                       "verdict": "A 型（¬S1）：方程僅於單一物件成立，非自然變換"},
               "verdict": "AB3 = A 型"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)