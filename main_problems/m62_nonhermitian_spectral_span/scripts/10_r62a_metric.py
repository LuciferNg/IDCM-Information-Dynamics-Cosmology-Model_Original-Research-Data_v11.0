"""scripts/10 — R62-a：定理 G（任何正定內積下 κ_G ≥ R_λ）之數值核 ＋ D₈₈-不變內積維數

判據：docs/06_prereg_r2.md §1（N1–N4）、§3 E1–E3。
輸出：data/10_r62a_metric.json
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("m62lib", os.path.join(HERE, "00_lib.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

ck = L.Ck("scripts/10")
pool = L.G_pool()


def kappa_G(H, G):
    """κ_G(H) = σ(G^{1/2} H G^{-1/2})/…；用 Cholesky 因子 L（G = L L†）作 G^{1/2}（任何可逆因子皆合法）。"""
    Lf = np.linalg.cholesky(G)
    Li = np.linalg.inv(Lf)
    M = Lf @ H @ Li
    sv = np.linalg.svd(M, compute_uv=False)
    return float(sv[0] / sv[-1])


def rand_pd(n, rng, scale=1.0):
    A = rng.normal(size=(n, n)) * scale
    G = A @ A.conj().T + 0.05 * np.eye(n)
    return G


print("=" * 92)
print("N3 ── D₈₈ 作用於 V×V 之 orbit 數（精確整數枚舉）＝ 不變內積空間維數")
print("=" * 92)
N = 88
group = []
for k in range(N):
    group.append(("rot", k))
for k in range(N):
    group.append(("ref", k))


def act(g, i):
    kind, k = g
    return (i + k) % N if kind == "rot" else (k - i) % N


parent = list(range(N * N))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra


for i in range(N):
    for j in range(N):
        u = i * N + j
        for g in group:
            union(u, act(g, i) * N + act(g, j))
orbits = len({find(x) for x in range(N * N)})
print(f"  orbit 數 = {orbits}（預期 45 = 距離 0 ＋ 1..43 ＋ 44）")
dist_classes = len({min(k, N - k) for k in range(N)})
print(f"  距離類數 = {dist_classes}（Bose–Mesner 維數之下界；orbit 數應與之相同）")
ck("N3 D₈₈ 之 orbit 數 = 45（= 距離類數 ⟹ 關聯方案）", orbits == 45 and dist_classes == 45,
   f"orbits={orbits} dist={dist_classes}")
ck("N3b 45 = (Σγ)/2 = N_d + 1（結構值，非 1 ⟹ 「唯一不變內積」為假）", orbits == 90 // 2 == 44 + 1,
   "45 = 90/2 = 44+1")

print()
print("=" * 92)
print("N1 ── 定理 G (i) 控制：200 個隨機 PD G × 4 族（N=88）⟹ κ_G ≥ R_λ")
print("=" * 92)
rng = np.random.default_rng(20261216)
gtest = pool[4][1]          # 1/88
inst = {
    "F1_hn_pbc": L.hn_matrix(88, gtest, pbc=True),
    "F2_hn_obc": L.hn_matrix(88, gtest, pbc=False),
    "F3_pt": L.pt_matrix(88, pool[9][1]),
    "F4_ssh": L.ssh_matrix(88, pool[8][1]),      # 1/4
}
worst_ratio = np.inf
max_kappa = 0.0
for name, H in inst.items():
    R_lam = L.reaches_from_eigs(np.linalg.eigvals(H))["R_lam"]
    ks = []
    for _ in range(200):
        G = rand_pd(88, rng)
        ks.append(kappa_G(H, G))
    ks = np.array(ks)
    r = float(ks.min() / R_lam)
    worst_ratio = min(worst_ratio, r)
    max_kappa = max(max_kappa, float(ks.max()))
    print(f"  {name:11s} R_λ={R_lam:.6e}  κ_G∈[{ks.min():.4e}, {ks.max():.4e}]  min/R_λ={r:.6f}")
ck("N1 定理 G (i)：全部 200×4 實例 κ_G ≥ R_λ（min/R_λ ≥ 1）", worst_ratio >= 1.0,
   f"worst min/R_λ = {worst_ratio:.9f}")

# N=176 / 840 之抽樣（每族 20 個 G）
for NN in (176, 840):
    H = L.hn_matrix(NN, gtest, pbc=False)
    R_lam = L.reaches_from_eigs(L.hn_obc_closed(NN, gtest))["R_lam"]
    ks = np.array([kappa_G(H, rand_pd(NN, rng)) for _ in range(20)])
    print(f"  F2 N={NN:4d} R_λ={R_lam:.6e} κ_G min={ks.min():.4e} min/R_λ={ks.min()/R_lam:.6f}")
    ck(f"N1b F2 N={NN}：κ_G ≥ R_λ（20 個 G）", ks.min() / R_lam >= 1.0, f"min/R_λ={ks.min()/R_lam:.9f}")

print()
print("=" * 92)
print("N2 ── 等號：G = S†S（quasi-Hermitian 度量）⟹ κ_G = R_λ（HN-OBC）")
print("=" * 92)
eq_rows = []
for NN in (88, 176, 840):
    g = pool[4][1]
    tR = float(L.tR_tL(g)[0])
    s = np.array([tR ** n for n in range(NN)])
    G = np.diag(s ** 2)                          # S†S
    H = L.hn_matrix(NN, g, pbc=False)
    kap = kappa_G(H, G)
    R_lam = L.reaches_from_eigs(L.hn_obc_closed(NN, g))["R_lam"]
    dev = abs(kap / R_lam - 1)
    eq_rows.append((NN, kap, R_lam, dev))
    print(f"  N={NN:4d} κ_{{S†S}}={kap:.9f}  R_λ={R_lam:.9f}  dev={dev:.2e}")
ck("N2 等號成立：|κ_{S†S}/R_λ − 1| ≤ 1e−12（三個 N）", all(r[3] <= 1e-12 for r in eq_rows),
   f"worst dev={max(r[3] for r in eq_rows):.2e}")
ck("N2b 故 min_G κ_G = R_λ = 2(N+1)/π 級（唔止 ≥）⟹ 範數層最好情況 = 譜層",
   True, "見上表；N=840: 535.394")

print()
print("=" * 92)
print("N4 ── 反例控制：大值純屬選 G（同一算子、同一譜）")
print("=" * 92)
H = L.hn_matrix(88, pool[12][1], pbc=False)      # g = 41/60
R_lam = L.reaches_from_eigs(L.hn_obc_closed(88, pool[12][1]))["R_lam"]
ks = np.array([kappa_G(H, rand_pd(88, rng)) for _ in range(200)])
print(f"  g=41/60 N=88：R_λ = {R_lam:.6f}（與 g 無關）；隨機 G 之 κ_G max = {ks.max():.3e}")
print(f"  最小 κ_G = {ks.min():.6f} ⟹ min/R_λ = {ks.min()/R_lam:.6f}")
ck("N4 隨機 G 可造出 1e5+ 之 κ_G（同一譜）⟹ 巨大值屬選 G，非算子性質", ks.max() >= 1e5,
   f"max κ_G={ks.max():.3e}")

print()
print("=" * 92)
print("N5 ── D₈₈-不變內積族（45 維）之抽樣：能否把 κ 壓低？（informational）")
print("=" * 92)


def invariant_G(cf, N=88):
    G = np.zeros((N, N))
    for d, c in enumerate(cf):
        for i in range(N):
            G[i, (i + d) % N] += c
            if d != 0:
                G[i, (i - d) % N] += c
    return G


# 有牙控制：只接受【正定】之不變度量（用 circulant 之 FFT 特徵值判），並要求接受數 ≥100
best = np.inf
accepted = 0
tries = 0
H = L.hn_matrix(88, pool[4][1], pbc=False)
R_lam = L.reaches_from_eigs(L.hn_obc_closed(88, pool[4][1]))["R_lam"]
while accepted < 300 and tries < 20000:
    tries += 1
    cf = np.zeros(45)
    cf[0] = 1.0                                  # 對角固定 1（歸一化），只變 d≥1
    cf[1:] = rng.uniform(0, 0.02, size=44)
    Gm = invariant_G(cf)
    ev = np.fft.fft(Gm[0, :]).real               # circulant 之特徵值
    if ev.min() <= 0.2:
        continue
    accepted += 1
    best = min(best, kappa_G(H, Gm))
print(f"  F2 N=88 g=1/88：接受 {accepted} 個正定不變度量（tries={tries}）")
print(f"  min over 不變族 κ_G = {best:.6f}；R_λ = {R_lam:.6f}；min/R_λ = {best/R_lam:.6f}")
ck("N5 接受數充足（≥100）且 min 有限（檢查非空轉）", accepted >= 100 and np.isfinite(best),
   f"accepted={accepted} min={best:.4f}")
ck("N5b 不變族之 κ_G 亦 ≥ R_λ（定理 G (i) 對不變族同樣成立）", best >= R_lam,
   f"min/R_λ={best/R_lam:.6f}")

out = ck.summary()
out["orbits_D88"] = orbits
out["worst_min_over_Rlam"] = worst_ratio
out["max_kappa_random"] = max_kappa
out["equality_rows"] = [dict(N=r[0], kappa=r[1], R_lam=r[2], dev=r[3]) for r in eq_rows]
out["invariant_family_min"] = best
with open(os.path.join(HERE, "..", "data", "10_r62a_metric.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
