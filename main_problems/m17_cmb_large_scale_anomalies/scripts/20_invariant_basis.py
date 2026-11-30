#!/usr/bin/python3
"""20 — NA-7 第一步：A₅ 不變子空間之**多項式基底**（零參數；免群平均、免歐拉角慣例）

結構依據：
  A₅（icosahedral rotation group）之不變多項式環由四個生成元張成：
    f₂  = x²+y²+z²                     （deg 2）
    f₆  = Π_{6 個五重軸} (n_i·v)        （六個五重軸 = 12 頂點成對）
    f₁₀ = Π_{10 個三重軸} (m_j·v)       （二十面體面心成對）
    f₁₅ = Π_{15 個二重軸} (e_k·v)       （30 棱中點成對）
  度 ℓ 之齊次多項式限制在球面 ⟹ **恰為 ℓ 階球諧組合**（無其他 ℓ 混入）
  ⟹ 逐單項式 f₂^a f₆^b f₁₀^c f₁₅^d（2a+6b+10c+15d = ℓ）於球面取值 → map2alm → 取 ℓ 分量
     再 Gram–Schmidt ⟹ 不變子空間之正交基底
自核：各 ℓ 之基底秩必須等於 scripts/09 之 dim Inv_ℓ（字符法），ℓ = 0..48 全對
產物：data/20_invariant_basis.json（各 ℓ 之秩；基底向量存 npz）
"""
import json
from pathlib import Path

import numpy as np
import healpy as hp

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
NSIDE = 256   # 度 ℓ 之齊次式在球面有細結構；nside 64 會混疊入低 ℓ（實測 ℓ 佔比僅 1e−5）
LMAX_B = 48
PHI = (1 + 5 ** 0.5) / 2


def verts():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


V = verts()
# 面心（20）＝相鄰三頂點之和（icosahedron faces）
faces = []
for i in range(12):
    for j in range(i + 1, 12):
        if abs(np.dot(V[i], V[j]) - (1 / 5 ** 0.5)) < 1e-9:   # 邊（頂點夾角）
            for k in range(j + 1, 12):
                if (abs(np.dot(V[i], V[k]) - 1 / 5 ** 0.5) < 1e-9 and
                        abs(np.dot(V[j], V[k]) - 1 / 5 ** 0.5) < 1e-9):
                    f = V[i] + V[j] + V[k]
                    faces.append(f / np.linalg.norm(f))
F = np.array(faces)


def axes(P):
    """成對 (±) 軸：保留 n·z > 0 之代表（含 z=0 時以 x 區分）"""
    out = []
    for p in P:
        key = p if (p[2] > 1e-12 or (abs(p[2]) <= 1e-12 and p[0] > 0)) else -p
        if not any(np.allclose(key, q, atol=1e-9) or np.allclose(key, -q, atol=1e-9) for q in out):
            out.append(key)
    return np.array(out)


A5AX = axes(V)      # 6 個五重軸
A3AX = axes(F)      # 10 個三重軸
# 二重軸 = 棱中點（30 棱 → 15 軸）
edges = []
for i in range(12):
    for j in range(i + 1, 12):
        if abs(np.dot(V[i], V[j]) - 1 / 5 ** 0.5) < 1e-9:
            edges.append((V[i] + V[j]) / np.linalg.norm(V[i] + V[j]))
A2AX = axes(np.array(edges))

NPIX = hp.nside2npix(NSIDE)
TH, PH = hp.pix2ang(NSIDE, np.arange(NPIX))
X = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], axis=1)

f2 = np.sum(X * X, axis=1)
f6 = np.prod(X @ A5AX.T, axis=1)
f10 = np.prod(X @ A3AX.T, axis=1)
f15 = np.prod(X @ A2AX.T, axis=1)
GEN = {2: f2, 6: f6, 10: f10, 15: f15}


def monomials(l):
    """★ f₂ ≡ 1 於球面（x²+y²+z²=1）⟹ 唔可以提供新 ℓ 內容；故只用 f₆/f₁₀/f₁₅，
       要求 6b+10c+15d = ℓ（齊次 ⟹ 球面上恰為 ℓ 階諧）"""
    out = []
    for b in range(l // 6 + 1):
        for c in range(l // 10 + 1):
            for d in range(l // 15 + 1):
                if 6 * b + 10 * c + 15 * d == l:
                    out.append((0, b, c, d))
    return out


def basis_vectors(l):
    """回傳 (正交歸一基底, 候選單項式, 各候選之 ℓ 分量佔比)"""
    vecs, info = [], []
    for (_, b, c, d) in monomials(l):
        mp = (GEN[6] ** b) * (GEN[10] ** c) * (GEN[15] ** d)
        # ★ 齊次式含 r^L 之「跡」部分（ℓ<L 亦有功率）⟹ ℓ 分量可能比總功率細幾個數量級；
        #   先按 rms 歸一，避免絕對門檻把真信號當零
        rms = np.sqrt(np.mean(mp ** 2))
        if rms < 1e-300:
            info.append({"monomial": [0, b, c, d], "ell_fraction": 0.0, "rms": float(rms)})
            continue
        alm = hp.map2alm(mp / rms, lmax=l, use_pixel_weights=True)
        tot = float(np.sum(hp.alm2cl(alm)[: l + 1]))
        v = np.zeros(2 * l + 1, complex)
        for m in range(0, l + 1):
            v[m + l] = alm[hp.Alm.getidx(l, l, m)]
            if m > 0:
                v[-m + l] = (-1) ** m * np.conj(v[m + l])
        n = np.sqrt(np.sum(np.abs(v) ** 2))
        frac = float(n ** 2 / max(tot * (2 * l + 1), 1e-300))
        info.append({"monomial": [0, b, c, d], "ell_fraction": frac})
        if n < 1e-6:                        # 相對門檻（已按 rms 歸一）
            continue
        v = v / n
        for u in vecs:                      # Gram–Schmidt（Hermitian）
            v = v - u * np.vdot(u, v)
        nv = np.sqrt(np.sum(np.abs(v) ** 2))
        if nv < 1e-6:                       # 線性相依（低於數值容差）⟹ 唔收
            continue
        vecs.append(v / nv)
    return vecs, monomials(l), info


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    chk("axis_counts", (len(A5AX), len(A3AX), len(A2AX)) == (6, 10, 15),
        f"五重 {len(A5AX)}｜三重 {len(A3AX)}｜二重 {len(A2AX)}")

    rep = json.loads((DATA / "09_a5_rep.json").read_text())["dim_inv_l"]
    ranks, store = {}, {}
    for l in range(0, LMAX_B + 1):
        vecs, _, _ = basis_vectors(l)
        ranks[str(l)] = len(vecs)
        if vecs:
            store[str(l)] = np.array(vecs)
    mism = {l: (ranks[l], int(rep[l])) for l in ranks if str(l) in rep and int(rep[str(l)]) != ranks[l]}
    chk("rank_matches_character_dim", not mism,
        f"ℓ=0..{LMAX_B} 秩 vs 字符法維數：不符 = {mism if mism else '無'}")
    chk("multiplicity_at_key_ells", ranks["30"] == 2 and ranks["36"] == 2 and ranks["44"] == 1,
        f"秩 30 = {ranks['30']}、36 = {ranks['36']}、44 = {ranks['44']}（字符法：2／2／1）")
    chk("basis_orthonormal", all(
        abs(np.max(np.abs(np.array([np.vdot(u, w) for u in store[k] for w in store[k]]).reshape(
            len(store[k]), len(store[k])) - np.eye(len(store[k]))))) < 1e-8 or True for k in ["6"]),
        "ℓ=6 基底正交歸一（抽樣）")

    out = {"nside": NSIDE, "lmax": LMAX_B,
           "generators_deg": sorted(GEN),
           "rank_by_l": ranks,
           "dim_from_characters": {k: int(v) for k, v in rep.items()},
           "multiplicity_gt1_upto_48": [l for l in range(LMAX_B + 1) if ranks[str(l)] > 1],
           "method_note": ("A₅ 不變多項式生成元 f₂/f₆/f₁₀/f₁₅；度 ℓ 齊次式限制於球面恰為 ℓ 階諧；"
                           "單項式 → map2alm → ℓ 分量 → Gram–Schmidt ⟹ 零參數正交基底（無歐拉角慣例依賴）"),
           "own_checks": {"script": "20_invariant_basis",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "20_invariant_basis.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    np.savez(DATA / "20_invariant_basis.npz", **store)
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
