#!/usr/bin/python3
"""15 — T3 缺陷型判定：域壁 vs texture（群論判定，零參數）

判據：
  D1 A₅ 係**離散**群（無連續子群）⟹ 勢能對稱群若恰為 A₅，真空流形為 12 點（離散）
     ⟹ π₀ = 12 ⟹ 域壁存在（不同真空相接處）
  D2 若勢能實為 SO(3) 連續對稱（A₅ 只是其子群），真空流形為連續 coset ⟹ π₀ = 0，缺陷為
     texture／monopole（π₃／π₂），**無域壁**，亦無離散真空可數
機核：最小非恆等旋轉角（連續子群必含任意接近 0 之角）；A₅ 之階；3 維載體軌道大小
產物：data/15_defect_type.json
"""
import json
from pathlib import Path

import numpy as np

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
PHI = (1 + 5 ** 0.5) / 2


def verts():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


def rot(n, k):
    a = np.deg2rad(72.0 * k)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)


def group():
    V = verts()
    gen = [rot(V[0], 1), rot(V[1], 1)]
    seen, out, fr = {}, [], [np.eye(3)] + gen
    while fr:
        R = fr.pop()
        k = tuple(np.round(R, 7).ravel())
        if k in seen:
            continue
        seen[k] = R
        out.append(R)
        for g in gen:
            fr.append(R @ g)
    return out


def main():
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    G = group()
    angles = np.array([np.rad2deg(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))) for R in G])
    nz = angles[angles > 1e-6]
    chk("group_order_60", len(G) == 60, f"{len(G)}")
    chk("discrete_no_small_angles", float(nz.min()) > 30.0,
        f"最小非恆等旋轉角 = {float(nz.min()):.6f}°（連續子群必含任意小角 ⟹ 判離散）")
    chk("angle_spectrum_finite", len(np.unique(np.round(nz, 6))) <= 6,
        f"非零角之相異值 = {sorted(set(np.round(nz, 6).tolist()))}")

    V = verts()
    orb_v = {tuple(np.round(R @ V[0], 6)) for R in G}
    rng = np.random.default_rng(3)
    gen_vec = rng.normal(size=3)
    gen_vec /= np.linalg.norm(gen_vec)
    orb_g = {tuple(np.round(R @ gen_vec, 6)) for R in G}
    chk("vertex_orbit_12", len(orb_v) == 12, f"頂點軌道 = {len(orb_v)}")
    chk("generic_orbit_60", len(orb_g) == 60, f"一般 3-向量軌道 = {len(orb_g)}")

    out = {
        "group_order": 60,
        "min_nonidentity_angle_deg": float(nz.min()),
        "angle_values_deg": sorted(set(np.round(nz, 6).tolist())),
        "vertex_orbit": len(orb_v),
        "generic_orbit": len(orb_g),
        "verdict": {
            "if_potential_symmetry_is_A5": "真空流形 = 12 點（離散）⟹ π₀ = 12 ⟹ **域壁**（壁型 = C(12,2) = 66）；位置 ℓ_d = 44",
            "if_potential_symmetry_is_SO3": "真空流形連續 ⟹ π₀ = 0 ⟹ **texture／monopole**，無域壁、無離散真空可數",
            "criterion": "判別點 = 勢能是否只具 A₅（離散）對稱；本記錄無勢能，故僅能判定幾何側（離散 12 點）並列可證偽條件",
        },
        "observational_bound_from_scripts14": "域壁於 ℓ=44 帶之貢獻 ≤ 6.67%（95%）",
        "own_checks": {"script": "15_defect_type", "n_pass": sum(1 for c in checks if c["ok"]),
                       "n_total": len(checks), "n_fail": sum(1 for c in checks if not c["ok"])},
        "checks": checks,
    }
    (DATA / "15_defect_type.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
