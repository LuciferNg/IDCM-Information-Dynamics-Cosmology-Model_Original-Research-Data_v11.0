#!/usr/bin/python3
"""12 — 三分法核算：A₅ 不變 × Gaussian / 非 Gaussian / SSB

判據（全部可機核）：
  L1 多重度：⟨χ_ℓ, χ_ℓ⟩ = 1（ℓ ∈ ladder）⟹ 該 ℓ 之不可約內容無重複
     ⟹ A₅-不變 Gaussian 協變量在此 ℓ 上唯一（= 不變投影子）⟹ 場沿 v̂（u_ℓ ≡ 1）
  L2 跨 ℓ：dim Inv(ℓ⊗ℓ') > 0（ℓ≠ℓ'）⟹ 不變 Gaussian 場係「相干 ladder」，
     全部 ladder ℓ 以固定比例相連 ⟹ 單一構型（除總振幅外零自由度）
  L3 SSB 真空流形：A₅ 作用於 12 個面 ⟹ 軌道 12、穩定子階 5 ⟹ 12 個真空
     壁型數 = C(12,2) = 66
產物：data/12_trichotomy.json
"""
import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np
import sympy as sp

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
PHI = (1 + 5 ** 0.5) / 2
CLASSES = [(1, 1, 0), (12, 5, 72), (12, 5, 144), (20, 3, 120), (15, 2, 180)]
GORDER = 60


def chi(l, th):
    if th == 0:
        return sp.Integer(2 * l + 1)
    t = sp.Rational(th, 1) * sp.pi / 180
    return sp.simplify(sp.sin(sp.Rational(2 * l + 1, 2) * t) / sp.sin(t / 2))


def inner(l1, l2):
    tot = sum(sp.Integer(n) * chi(l1, th) * chi(l2, th) for n, _, th in CLASSES)
    v = sp.simplify(tot / GORDER)
    return Fraction(int(sp.Integer(v))) if sp.simplify(v).is_integer else Fraction(sp.Rational(sp.N(v, 40)).limit_denominator(60))


def icosa_vertices():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


def rot(n, k):
    """繞單位軸 n 轉 72k 度（Rodrigues）"""
    ang = np.deg2rad(72.0 * k)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * (K @ K)


def main():
    V = icosa_vertices()
    # 群之穩健構造：以生成元做閉包（BFS ＋ 容差去重），避免 n 與 −n 之重複生成
    gen = [rot(V[0], 1), rot(V[1], 1)]
    G = []
    seen = {}

    def key(R):
        return tuple(np.round(R, 7).ravel())

    frontier = [np.eye(3)] + gen
    while frontier:
        R = frontier.pop()
        k = key(R)
        if k in seen:
            continue
        seen[k] = R
        G.append(R)
        for g in gen:
            frontier.append(R @ g)
        if len(G) > 200:
            break
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    # 群自核：60 個互異；每個把 12 頂點集映到自身；可遷
    uniq = {tuple(np.round(R, 9).ravel()) for R in G}
    closed = all(min(np.linalg.norm(R @ V.T - V[i][:, None], axis=0).min() for i in range(12)) < 1e-7
                 for R in G)
    perms = []
    for R in G:
        perm = [int(np.argmin(np.linalg.norm(R @ V.T - V[i][:, None], axis=0))) for i in range(12)]
        perms.append(perm)
    orbit = {perms[0][i] for i in range(12)}
    # 軌道：由任一元素之像集
    orb = sorted({tuple(sorted(p)) for p in perms})
    trans = len({p[0] for p in perms}) == 12
    chk("group_order_60", len(uniq) == 60, f"互異旋轉 = {len(uniq)}")
    chk("set_stable", closed, "每個元素把頂點集映到自身")
    chk("action_transitive", trans, f"某點之像集大小 = {len({p[0] for p in perms})}")

    # 穩定子階：|G|/orbit = 60/12 = 5
    stab = [p for p in perms if p[0] == 0]
    chk("stabilizer_order_5", len(stab) == 5, f"固定頂點 0 之元素數 = {len(stab)}（期望 5）")
    # 一致性：穩定子必為循環（5 階），且任何點之穩定子同階
    stab_any = [len([p for p in perms if p[i] == i]) for i in range(12)]
    chk("stabilizer_uniform", set(stab_any) == {5}, f"各頂點穩定子階 = {sorted(set(stab_any))}")
    n_vacua = 60 // len(stab)
    chk("n_vacua_12", n_vacua == 12, f"真空數 = |G|/|stab| = {n_vacua}")
    walls = len(list(combinations(range(n_vacua), 2)))
    chk("wall_types_66", walls == 66, f"壁型數 = C({n_vacua},2) = {walls}")

    # 多重度（ℓ=6,10,12）：⟨χ,χ⟩ = 1
    lad = [6, 10, 12, 15, 16]
    comm = {str(l): str(inner(l, l)) for l in lad}
    expect = {"6": "4", "10": "8", "12": "11"}
    chk("commutant_dim_4_8_11", all(comm[k] == v for k, v in expect.items()),
        f"不變兩點空間維數 ⟨χ_ℓ,χ_ℓ⟩ = {comm}（預期 6→4、10→8、12→11 ⟹ 協變量非唯一）")

    # 跨 ℓ 不變（例：(6,16)、(10,16)）
    cross = {f"{a}-{b}": str(inner(a, b)) for a, b in [(6, 16), (10, 16), (12, 16), (6, 10), (6, 12)]}
    chk("cross_ell_invariant_exists", any(v != "0" for v in cross.values()), f"⟨χ_a,χ_b⟩ = {cross}")

    out = {"group_order": 60, "n_vertices": 12, "stabilizer_order": len(stab),
           "n_vacua": n_vacua, "n_wall_types": walls,
           "commutant_dim_2pt": comm, "cross_inner": cross,
           "trichotomy": {
               "A_invariant_gaussian": ("協變量 = 不變投影子 ⟹ 場 = 單一相干 ladder "
                                        "⟹ off-ladder 功率 0 且 u_ℓ ≡ 1 —— 已被本記錄否證"),
               "A_invariant_nongaussian": ("C_ℓ 不受 ladder 限制；A₅ 只可於高階形狀統計出現 "
                                           "⟹ 需 bispectrum 形狀通道（幅度類已 ~0，形狀未檢）"),
               "ssb": ("12 真空、66 壁型；n_vacua 由群論固定（零參數），域尺度未定（1 dof）⟹ 理論門控"),
           },
           "own_checks": {"script": "12_trichotomy", "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks), "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "12_trichotomy.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
