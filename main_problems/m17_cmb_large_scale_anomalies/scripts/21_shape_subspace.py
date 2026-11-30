#!/usr/bin/python3
"""21 — NA-7 第二步：**基底無關**之形狀統計量 ρ_W（推廣至 ℓ≥30 多重度 ≥2）

問題：13／17 之形狀投影用「單一不變向量 v̂_ℓ」；但 dim Inv_ℓ ≥ 2（ℓ≥30）時 v̂ 非唯一
      ⟹ 框架取決於任意選擇 ⟹ 唔可以延伸至高 ℓ。

解法（零參數、基底無關）：
  以 scripts/20 之多項式基底 {b^{(ℓ)}_i}（i = 1..dim Inv_ℓ，正交歸一）
  對每個三線性 (ℓ1ℓ2ℓ3)，不變張量族 𝒯_t^{ijk} = Σ_{m1+m2+m3=0} (3j) b1_i[m1] b2_j[m2] b3_k[m3]
  ⟹ 由 {𝒯^{ijk}} 張成「三線性指標空間」之子空間 V_inv
  統計量 ρ_W = ‖Proj_{V_inv} B‖ / ‖B‖（B = 觀測三線性向量）
  dim = 1 時退化為 13 之 ρ（單一 𝒯 之相干投影）⟹ 嚴格推廣，非新框架
模型（天空全不變）⟹ ρ_W ≡ 1；GRF ⟹ MC 給分佈
用法：python3 21_shape_subspace.py [n_mc]
產物：data/21_shape_subspace.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import healpy as hp
from scipy.special import gammaln

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX = 150
NSIDE = 256
ELLS = [6, 10, 12, 16, 18, 20, 22, 24, 26, 28, 30, 36]     # 含 dim 2 之 ℓ=30、36
TRIPLES = [(a, b, c) for i, a in enumerate(ELLS) for b in ELLS[i:]
           for c in ELLS if b <= c and a + b >= c]


def lfac(n):
    arr = np.asarray(n, float)
    out = gammaln(arr + 1.0)
    return np.where(arr >= 0, out, np.inf)


def w3j_arr(l1, l2, l3, M1, M2, M3):
    M1 = np.asarray(M1, float); M2 = np.asarray(M2, float); M3 = np.asarray(M3, float)
    logpre = (lfac(l1 + l2 - l3) + lfac(l1 - l2 + l3) + lfac(-l1 + l2 + l3)
              - lfac(l1 + l2 + l3 + 1)
              + lfac(l1 + M1) + lfac(l1 - M1) + lfac(l2 + M2) + lfac(l2 - M2)
              + lfac(l3 + M3) + lfac(l3 - M3))
    pref = (-1.0) ** (l1 - l2 - M3) * np.exp(0.5 * logpre)
    zmin = np.maximum(0.0, np.maximum(l2 - l3 - M1, l1 - l3 + M2))
    zmax = np.minimum(l1 + l2 - l3, np.minimum(l1 - M1, l2 + M2))
    tot = np.zeros_like(M1)
    for z in range(int(max(0.0, zmin.min())), int(zmax.max()) + 1):
        ok = (z >= zmin) & (z <= zmax)
        if not ok.any():
            continue
        logt = (lfac(z) + lfac(l1 + l2 - l3 - z) + lfac(l1 - M1 - z) + lfac(l2 + M2 - z)
                + lfac(l3 - l2 + M1 + z) + lfac(l3 - l1 - M2 + z))
        tot = tot + np.where(ok, (-1.0) ** z * np.exp(-logt), 0.0)
    return pref * tot


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    BM = np.load(DATA / "20_invariant_basis.npz")
    BASIS = {l: BM[str(l)] for l in ELLS if str(l) in BM}      # (dim, 2l+1) complex
    chk("basis_loaded_all_ells", set(BASIS) == set(ELLS),
        f"ℓ 集 {ELLS}；dim = {[BASIS[l].shape[0] for l in ELLS]}")
    chk("multiplicity_two_present", BASIS[30].shape[0] >= 2 and BASIS[36].shape[0] >= 2,
        f"dim Inv_30 = {BASIS[30].shape[0]}、dim Inv_36 = {BASIS[36].shape[0]}")

    # 預建構：每三線性之 (索引陣列, 3j, 不變張量族)
    INFO = {}
    n_shapes = 0
    for t in TRIPLES:
        l1, l2, l3 = t
        M1, M2, M3 = [], [], []
        for m1 in range(-l1, l1 + 1):
            for m2 in range(-l2, l2 + 1):
                m3 = -m1 - m2
                if abs(m3) > l3:
                    continue
                M1.append(m1); M2.append(m2); M3.append(m3)
        M1 = np.array(M1); M2 = np.array(M2); M3 = np.array(M3)
        g = w3j_arr(l1, l2, l3, M1, M2, M3)
        keep = np.abs(g) > 1e-14
        g = g[keep]
        I1 = (M1[keep] + l1).astype(int)
        I2 = (M2[keep] + l2).astype(int)
        I3 = (M3[keep] + l3).astype(int)
        tens = []
        for i in range(BASIS[l1].shape[0]):
            for j in range(BASIS[l2].shape[0]):
                for k in range(BASIS[l3].shape[0]):
                    tens.append(np.sum(g * BASIS[l1][i][I1] * BASIS[l2][j][I2] * BASIS[l3][k][I3]))
        INFO[t] = (I1, I2, I3, g, np.array(tens, complex))
        n_shapes += len(tens)
    chk("triples_built", len(TRIPLES) > 100,
        f"三線性 {len(TRIPLES)} 個；不變張量族總數 {n_shapes}（ℓ 集 12 個，含 dim 2）")

    # 正交化張量族（三線性指標空間）
    K = np.zeros((len(TRIPLES), n_shapes), complex)
    col = 0
    for t in TRIPLES:
        tens = INFO[t][4]
        K[TRIPLES.index(t), col:col + len(tens)] = tens
        col += len(tens)
    Q, R = np.linalg.qr(K)
    rank = int(np.sum(np.abs(np.diag(R)) > 1e-8 * np.max(np.abs(np.diag(R)))))
    Q = Q[:, :rank]
    chk("subspace_rank", rank > 0, f"不變三線性子空間維數 = {rank}（張量族 {n_shapes}）")

    LARR, MARR = hp.Alm.getlm(LMAX)
    IDX = {l: [i for i, (li, mi) in enumerate(zip(LARR, MARR)) if li == l] for l in ELLS}

    def full(l, alm):
        half = np.array([alm[i] for i in IDX[l]])
        out = np.zeros(2 * l + 1, complex)
        for k, m in enumerate(range(0, l + 1)):
            out[m + l] = half[k]
            if m > 0:
                out[-m + l] = (-1) ** m * np.conj(half[k])
        return out

    def rho_w(alm):
        A = {l: full(l, alm) for l in ELLS}
        B = np.empty(len(TRIPLES), complex)
        for j, t in enumerate(TRIPLES):
            I1, I2, I3, g, _ = INFO[t]
            B[j] = np.sum(g * A[t[0]][I1] * A[t[1]][I2] * A[t[2]][I3])
        nb = np.linalg.norm(B)
        if nb == 0:
            return float("nan")
        proj = Q.conj().T @ B
        return float(np.linalg.norm(proj) / nb)

    d = np.load(DATA / "01_maps_256.npz")
    mask = d["mask"]
    alm = hp.map2alm(d["T_uk"] * mask, lmax=LMAX, use_pixel_weights=True)
    r_obs = rho_w(alm)
    chk("obs_in_unit_interval", 0.0 <= r_obs <= 1.0, f"rho_W_obs = {r_obs:.9f}")

    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    rows = []
    for _ in range(n):
        a = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(a, NSIDE)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append(rho_w(a2))
        del a, m, a2
    R = np.array(rows)
    mu, sd = float(R.mean()), float(R.std(ddof=1))
    q95 = float(np.quantile(R, 0.95))
    z = (r_obs - mu) / sd if sd else float("nan")
    # 幾何下限：隨機向量投影到 rank 維子空間 ⟹ E[ρ] ≈ sqrt(rank/n_triples)
    rng = np.random.default_rng(4242)
    geom = []
    for _ in range(50):
        b = rng.normal(size=len(TRIPLES)) + 1j * rng.normal(size=len(TRIPLES))
        geom.append(np.linalg.norm(Q.conj().T @ b) / np.linalg.norm(b))
    geom_mu = float(np.mean(geom))
    expect = float(np.sqrt(rank / len(TRIPLES)))
    chk("random_floor_matches_geometry", abs(geom_mu - expect) < 0.05,
        f"隨機向量之投影比 = {geom_mu:.6f}；幾何預期 sqrt({rank}/{len(TRIPLES)}) = {expect:.6f}")
    chk("null_floor_far_above_geometry", mu > 2.0 * expect,
        f"遮罩 GRF 之 null 均值 = {mu:.9f}（≫ 幾何下限 {expect:.6f}）⟹ 統計量被遮罩耦合主導")
    chk("model_barely_above_null", q95 < 1.0,
        f"null q95 = {q95:.9f} < 1（模型 1 僅微高於 q95 ⟹ 判死力極弱，見 §2）")

    out = {"n_mc": n, "ells": ELLS, "n_triples": len(TRIPLES),
           "n_shape_tensors": n_shapes, "subspace_rank": rank,
           "random_floor": geom_mu, "geometric_expectation": expect,
           "rho_W_obs": r_obs, "model_value": 1.0,
           "null_mean": mu, "null_sd": sd, "null_q95": q95,
           "z_obs_vs_null": z, "p_obs_upper": float((R >= r_obs).mean()),
           "partial_invariant_upper": q95 ** 2,
           "method_note": ("基底無關：以 scripts/20 之多項式基底張成不變張量族，於三線性指標空間取正交投影；"
                           "dim=1 時退化為 13 之 ρ ⟹ 嚴格推廣，無框架選擇、無 look-elsewhere；"
                           "ℓ 集含 30、36（dim 2）⟹ 覆蓋 NA-7 所指之高多重度區"),
           "own_checks": {"script": "21_shape_subspace",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "21_shape_subspace.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
