#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/23 — N9：鏈側結構「窮盡性」之可算部分（{E, M, γ} 聯合自同構）
=======================================================================
判據（跑前寫死；承接 docs/25 §六 新開 N9）：

  鏈側結構（宣告）：
    E  環圖 C₈₈ 之邊集                     ⟹ Aut(E) = D₈₈（|·| = 176）
    M  乘法群 (ℤ/88)^× 之作用              ⟹ 「保 M up to iso」= 落於 normalizer N(M)
    γ  譜 γ_n = 4cos²(πn/88)（44 模）       ⟹ 保 γ ⟹ 誘導之模置換須逐點固定（γ 嚴增）

  N9-a  |D₈₈ ∩ N(M)|（比 docs/25 之 D₈₈ ∩ M 更寬之界）—— 逐元素共軛檢定
  N9-b  D₈₈ ∩ N(M) ∩ Stab(γ) = ?
  N9-c  兩者皆 60 ∤ ⟹ A₅ 不可能（N7 結論不變，且界收緊）
  N9-d  判詞：N9 = 「列表窮盡性」屬判準（不可算）；可算者為「已列結構下之聯合自同構」
        ⟹ 本輪將 N7 之「∩ M」升級為「∩ N(M)」（更寬仍封）

零 import 上游。
"""
import json
import os
import sys
from math import cos, gcd, pi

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
RNG = tuple(range(N))
UNITS = [a for a in range(1, N) if gcd(a, N) == 1]

print("=" * 78)
print("M24 scripts/23 — N9：{E, M, γ} 聯合自同構（N7 之界收緊）")
print("=" * 78)


def cp(p):                      # 轉 tuple
    return tuple(p)


def inv(p):
    q = [0] * N
    for i, v in enumerate(p):
        q[v] = i
    return tuple(q)


def comp(a, b):                 # (a∘b)(x) = a(b(x))
    return tuple(a[b[i]] for i in range(N))


D88 = [cp([(i + k) % N for i in range(N)]) for k in range(N)] + \
      [cp([(k - i) % N for i in range(N)]) for k in range(N)]
MUL = {cp([(a * i) % N for i in range(N)]) for a in UNITS}
print(f"  |D₈₈| = {len(D88)}｜|M| = {len(MUL)}")

# ── N9-a  D₈₈ ∩ N(M) ────────────────────────────────────────────
inter = []
for d in D88:
    di = inv(d)
    conj = {comp(comp(d, m), di) for m in MUL}
    if conj == MUL:
        inter.append(d)
print(f"\n── N9-a  D₈₈ ∩ N(M) ──")
print(f"    元素數 = {len(inter)}")
for d in inter:
    k = d[0]
    kind = "旋轉" if d == cp([(i + k) % N for i in range(N)]) else "反射"
    print(f"      {kind} k={k:>2}")
ck("N9-a  |D₈₈ ∩ N(M)| = 4（先前 docs/25 只證 ∩ M = 2，本輪界更寬）",
   len(inter) == 4, f"{len(inter)}")

# ── N9-b  γ-stability ──────────────────────────────────────────
GAM = {}
for n in range(1, 45):
    GAM[n] = 4 * cos(pi * n / N) ** 2
dec = all(GAM[n] > GAM[n + 1] for n in range(1, 44))
print(f"\n── N9-b  γ 嚴格單調遞減？ {dec}（γ_1 = {GAM[1]:.12f}｜γ_44 = {GAM[44]:.12f}）──")
ck("N9-b0  γ 嚴格單調（44 值互異）⟹ 任何保 γ 之模置換必為恆等",
   dec, f"γ_1 = {GAM[1]:.6f} > γ_44 = {GAM[44]:.6f}")


# ★ 模集之正確定義：± 軌道中**排除 {0}**（站 0 非模）⟹ 模 = {44} ∪ {n, 88−n}（n = 1..43），共 44 個
MODESET = [frozenset({44})] + [frozenset({n, N - n}) for n in range(1, 44)]
assert len(MODESET) == 44 and len(set().union(*MODESET)) == 87      # 站 0 被排除


def orbit_of(x):
    x %= N
    return frozenset({x % N, (N - x) % N})


MODESET_S = set(MODESET)


def mode_perm(d):
    """站置換 d 誘導之模置換；若 d 把某模送出模集（例：模 {44} → 站 0）則回傳 None。"""
    mp = {}
    for Mo in MODESET:
        img = frozenset(d[x] for x in Mo)
        if img not in MODESET_S:
            return None
        mp[tuple(sorted(Mo))] = tuple(sorted(img))
    return mp


def gam_of(Mo):
    n = min(Mo)
    return 4 * cos(pi * n / N) ** 2


stab, left = [], []
for d in inter:
    mp = mode_perm(d)
    if mp is None:
        img44 = frozenset(d[x] for x in frozenset({44}))
        left.append((d[0], sorted(img44)))
        print(f"      k={d[0]:>2}：**離開模集**（模 {{44}} → {sorted(img44)}）⟹ 非模置換")
        continue
    fixed = all(k2 == v for k2, v in mp.items())
    ok = all(abs(gam_of(frozenset(k2)) - gam_of(frozenset(v))) < 1e-12 for k2, v in mp.items())
    print(f"      k={d[0]:>2}：誘導模置換 {'固定' if fixed else '非固定'}｜保 γ？ {ok}")
    if ok:
        stab.append(d)
ck("N9-b2  r₄₄ 與 s₄₄ 之排除理由 = 把模 {44} 送到站 0（離開模集），**不是**「不保 ± 配對」",
   len(left) == 2 and all(im == [0] for _, im in left), f"{left}")
print(f"    ⟹ |D₈₈ ∩ N(M) ∩ Stab(γ)| = {len(stab)}")
ck("N9-b  加 γ 後聯合自同構 = 2（ℤ₂）", len(stab) == 2, f"{len(stab)}")

# ── N9-c  A₅ 檢定 ───────────────────────────────────────────────
ck("N9-c  60 ∤ 4 且 60 ∤ 2 ⟹ A₅ 不可能（N7 結論不變，界由 ∩M 收緊至 ∩N(M)）",
   len(inter) % 60 != 0 and len(stab) % 60 != 0, f"4 / 2")

# ── N9-d  判詞 ──────────────────────────────────────────────────
print("""
── 判詞 ──
  N9 = 🟡 **部分可算**：
    可算（本輪）：已列結構 {E, M, γ} 之聯合自同構 = |D₈₈ ∩ N(M) ∩ Stab(γ)| = 2（ℤ₂）
                 若只要求 {E, M up to iso}（不加 γ）則 = 4（ℤ₂ × ℤ₂）
    不可算／屬判準：「鏈側結構只有 E, M, γ 三者」之窮盡性（列表完備性非數學命題）
  ⟹ N7 之 ✅ 不變，而界由「∩ M（2）」收緊為「∩ N(M)（4）」—— 更寬仍封
  ⟹ N9 之後續若要有進展，只能提出**新結構**（新可算對象），而不能靠現有三者再生出 A₅
""")
lg("N9-d  判詞記錄（部分可算；窮盡性屬判準）", "docs/26")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/23 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "23_n9_joint_automorphism.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "N9": {"d88_x_nM": len(inter), "d88_x_nM_elements": [d[0] for d in inter],
                      "with_gamma": len(stab),                      "gamma_strictly_decreasing": dec,
                      "gamma1": GAM[1], "gamma44": GAM[44],
                      "verdict": "{E,M}: 4（ℤ₂×ℤ₂）｜{E,M,γ}: 2（ℤ₂）；窮盡性屬判準"},
               "verdict": "N9 部分可算；N7 界收緊至 ∩N(M)"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)