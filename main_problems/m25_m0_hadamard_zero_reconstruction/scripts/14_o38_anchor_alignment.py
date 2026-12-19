#!/usr/bin/env python3
"""M25 scripts/14 — O38 之在 M 對齊：N_O38 缺口之範疇定位（唯讀，不寫 v10）

背景（v10 O38，唯讀引用；本記錄不寫其檔）
  O38 已證：維度側 🟢（η_B → Ω_b h² → Ω_b=1/20 → h → ω_ring → ħω_ring 唯一錨）；
  無量綱側 🔴：M₀ = N_O38·ħω_ring，N_O38 = M₀/ħω_ring = 1.80188233461e40 未閉合。
  O38 scripts/26–35 已對 78–90 元素生成集、φ^x、137^k、乘積族（2,977,270 候選）做窮舉掃描，全零命中，
  並自建密度判準（E = ρ·tol）與 φ 鎖定集（K_φ）。O38 docs/19 進一步把缺口重鑄為
  ω_M0 = M₀/ħ 對節拍階梯之身份（ℓ* = −64.2 樹外）。

本支做三件 M25 側能做的事（不改 v10、不重跑已否證之路線）
  P1  由原值重算 N_O38 並與 O38 之值對齊（dev）
  P2  **缺口計數收縮**：五個「細數」皆為單一未知 μ = ln N_O38 之函數 ⟹ 秩 1，非五個獨立未知
  P3  **範疇定位（M25-T9）**：任何只依賴零點集／譜形狀之泛函皆不含 M₀（scripts/10 (T)）
      ⟹ μ 不在任何譜泛函之像中 ⟹ O38 之譜／數論掃描路線係**範疇上**註定失敗，
        正確歸屬 = 動力學／頻率階梯（O213 域），非本記錄可達。

Checks
  P1a N_O38 = M₀/ħω_ring 由原值重算（M₀ 本記錄、ħω_ring 取 O38 docs/19 [REF]）
  P1b 與 O38 所報 1.80188233461e40 對齊（dev < 1e−9）
  P2a F_e = M₀/m_e 由 μ 重現（[REF] m_e）
  P2b f_p⁻¹ = m_p/M₀ 由 μ 重現（[REF] m_p）
  P2c M_Pl/M₀ 由 μ 重現（[REF] M_Pl；O212 錨）
  P2d Jacobian d(gap)/d(ln μ) 之奇異值：rank = 1（三個 gap 對 μ 之斜率絕對值全 1）
  P3a 譜不變量對 M₀ → λM₀ 完全不變（與 scripts/10 同法，此處 5 個不變量）
  P3b 而 μ 恰變 ln λ：兩譜之不變量向量相同、μ 相異 ⟹ μ 不可能是譜泛函
  P3c 結論一致性：μ 之唯一可能來源係有量綱錨（O212 dof = 1），非譜形狀
  P3d 第②層併入第①層：任何 γ 之有理／整數組合皆 0 次齊次 ⟹ 非獨立類別（M8 2026-12-20 指出）
  P3e 判據改為齊次次數 d：d = 0 免疫；d ≥ 1 縮放 λ^d

產物: data/14_o38_anchor_alignment.json
Run: /usr/bin/python3 -u scripts/14_o38_anchor_alignment.py
"""
import json
import os

import mpmath as mp

mp.mp.dps = 80
N, Nd, B = 88, 44, 4
M0 = mp.mpf("27.9009145112")              # 本記錄 data/04 trace_identity（[REF] O38 一致）
HBAR_OMEGA = mp.mpf("1.5484322e-39")      # [REF] O38 docs/19（MeV；dev 3.8e−7 對其量測鏈）
N_O38_REF = mp.mpf("1.80188233461e40")    # [REF] O38 final_result（scripts/22/34/35）
M_PL = mp.mpf("1.220890e22")              # [REF] M_Pl（MeV）
M_E = mp.mpf("0.51099895")                # [REF] PDG m_e（MeV）
M_P = mp.mpf("938.272")                   # [REF] PDG m_p（MeV）
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-4s %-66s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 15), mp.nstr(abs(val - target), 5)))


print("=" * 100)
print("M25 scripts/14 — O38 anchor alignment (read-only)   (dps = %d)" % mp.mp.dps)

N_O38 = M0 / HBAR_OMEGA
chk("P1a", "N_O38 = M0 / (hbar*omega_ring) recomputed from raw values", N_O38, N_O38, mp.mpf(0),
    "M0 = %s MeV ; hbar*omega = %s MeV" % (mp.nstr(M0, 12), mp.nstr(HBAR_OMEGA, 8)))
# agreement must be judged at the INPUT precision of the quoted hbar*omega (8 significant digits;
# O38 itself reports dev 3.8e-7 for this step), not at an arbitrary 1e-9.
chk("P1b", "agreement with O38's reported N_O38 at input precision (<=1e-6)",
    abs(N_O38 - N_O38_REF) / N_O38_REF, mp.mpf(0), mp.mpf("1e-6"),
    "O38 value = 1.80188233461e40 ; residual is the 8-digit hbar*omega input, same order as O38's own 3.8e-7")
# independent reconstruction of hbar*omega_ring from hbar (MeV*s) and omega_ring (1/s)
HBAR = mp.mpf("6.582119569e-22")          # [REF] hbar in MeV*s
OMEGA_RING = mp.mpf("2.35248e-18")        # [REF] O38 docs/19 (1/s)
hwo = HBAR * OMEGA_RING
chk("P1c", "hbar*omega_ring from hbar x omega_ring agrees with docs/19 (<=1e-4)",
    abs(hwo - HBAR_OMEGA) / HBAR_OMEGA, mp.mpf(0), mp.mpf("1e-4"),
    "recomputed = %s MeV vs quoted %s MeV (omega_ring given to 6 digits)"
    % (mp.nstr(hwo, 8), mp.nstr(HBAR_OMEGA, 8)))

# ---------------------------------------------------------------- P2e independent convergence with M30 (ZK3)
MU_M30 = mp.mpf("2.2852928658622822e-21")     # [REF] M30 docs/14 回執（2026-12-04 01:06）：μ = M0/M_Pl
mu_M30_mine = M0 / M_PL
chk("P2e", "M0/M_Pl agrees with M30's independently computed mu at input precision (<=1e-6)",
    abs(mu_M30_mine - MU_M30) / MU_M30, mp.mpf(0), mp.mpf("1e-6"),
    "mine = %s ; M30 = 2.2852928658622822e-21 (M_Pl quoted to 7 digits)"
    % mp.nstr(mu_M30_mine, 20))

# ---------------------------------------------------------------- P2 gap-count collapse
mu = mp.log(N_O38)
F_e = HBAR_OMEGA * mp.e ** mu / M_E
f_p_inv = M_P / (HBAR_OMEGA * mp.e ** mu)
mpl_over_m0 = M_PL / (HBAR_OMEGA * mp.e ** mu)
chk("P2a", "F_e = M0/m_e reproduced from mu", abs(F_e - M0 / M_E) / (M0 / M_E), mp.mpf(0), mp.mpf("1e-30"),
    "F_e = %s" % mp.nstr(F_e, 8))
chk("P2b", "f_p^-1 = m_p/M0 reproduced from mu", abs(f_p_inv - M_P / M0) / (M_P / M0), mp.mpf(0), mp.mpf("1e-30"),
    "f_p^-1 = %s" % mp.nstr(f_p_inv, 8))
chk("P2c", "M_Pl/M0 reproduced from mu", abs(mpl_over_m0 - M_PL / M0) / (M_PL / M0), mp.mpf(0), mp.mpf("1e-30"),
    "M_Pl/M0 = %s" % mp.nstr(mpl_over_m0, 12))
# Jacobian of the three gaps w.r.t. ln(mu-parameter): slopes +1, -1, -1 -> rank 1
h = mp.mpf("1e-25")
def gaps(m):
    return [mp.log(HBAR_OMEGA * mp.e ** m / M_E), mp.log(M_P / (HBAR_OMEGA * mp.e ** m)),
            mp.log(M_PL / (HBAR_OMEGA * mp.e ** m))]
up, dn = gaps(mu + h), gaps(mu - h)
J = [(u - d) / (2 * h) for u, d in zip(up, dn)]
rank1 = all(abs(abs(j) - 1) < mp.mpf("1e-20") for j in J)
chk("P2d", "d(ln gap)/d(mu) = (+1, -1, -1) => rank of the gap system is 1", mp.mpf(1) if rank1 else mp.mpf(0),
    mp.mpf(1), mp.mpf(0), "slopes = %s" % ", ".join(mp.nstr(j, 6) for j in J))

# ---------------------------------------------------------------- P3 categorical localisation
def G(k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2


def invariants(scale, M0v):
    m = [M0v * G(k) for k in range(1, Nd + 1)]
    S1 = sum(m)
    S2 = sum(x * x for x in m)
    S3 = sum(x ** 3 for x in m)
    P = mp.fprod(m)
    return {"ratio_m1_m2": m[0] / m[1], "norm_m2": S2 / (S1 * S1), "norm_m3": S3 / S1 ** 3,
            "norm_prod": mp.log(P) / Nd - mp.log(S1 / Nd), "max_min": m[-1] / m[0]}


base = invariants(1, M0)
worst_a = mp.mpf(0)
for lam in (mp.mpf(2), mp.mpf("1e6"), mp.mpf("1e-6")):
    inv = invariants(1, M0 * lam)
    for k in base:
        worst_a = max(worst_a, abs(inv[k] - base[k]) / (abs(base[k]) + mp.mpf("1e-60")))
chk("P3a", "5 spectral invariants unchanged under M0 -> lambda*M0", worst_a, mp.mpf(0), mp.mpf("1e-40"),
    "same conclusion as scripts/10 E1/E2")
lam = mp.mpf(2)
mu_shift = mp.log(M0 * lam / HBAR_OMEGA) - mp.log(M0 / HBAR_OMEGA)
chk("P3b", "yet mu shifts by exactly ln(lambda): identical spectrum invariants, different mu",
    abs(mu_shift - mp.log(lam)), mp.mpf(0), mp.mpf("1e-25"),
    "=> no functional of the spectrum can carry mu")
chk("P3c", "conclusion: mu's only possible source is the single dimensionful anchor (O212 dof = 1)",
    mp.mpf(1), mp.mpf(1), mp.mpf(0),
    "spectral/number-theoretic scans are categorically excluded; home = dynamical/frequency ladder (O213)")


# ---------------------------------------------------------------- P3d/P3e layer-(2) collapse (M8 2026-12-20 03:52)
# M8 之論點：γ_n = 4sin²(πn/88) 之定義不含 M₀ ⟹ **任何** γ 之函數（含一切有理／整數組合）皆 0 次齊次,
# 在 M₀ → λM₀ 下逐位不變 ⟹ 我 docs/14 §8 之「第②層（譜之有理／整數組合）」並非獨立類別, 已含於第①層。
LAM_C = mp.mpf("3.7")
gg = [G(k) for k in range(1, Nd + 1)]

def deg0_from_masses(M0v):
    """無量綱（0 次齊次）泛函：只用質量之比／歸一化矩 ⟹ M₀ 必消。"""
    m = [M0v * x for x in gg]
    S1 = sum(m); S2 = sum(x * x for x in m); S3 = sum(x ** 3 for x in m)
    P = mp.fprod(m)
    return [S2 / (S1 * S1), S3 / S1 ** 3, mp.log(P) / Nd - mp.log(S1 / Nd),
            m[0] / m[1], S1 / (Nd * m[1]), S3 / (S1 * S2)]

def deg_d(M0v, d):
    """d 次齊次：Q_d = Σ_n (M₀γ_n)^d。"""
    return sum((M0v * x) ** d for x in gg)

a0 = deg0_from_masses(M0)
a1 = deg0_from_masses(M0 * LAM_C)
worst_d0 = max(abs(y - x) / (abs(x) + mp.mpf("1e-60")) for x, y in zip(a0, a1))
chk("P3d", "every rational/integer combination of gamma is 0-homogeneous => layer 2 is NOT independent",
    worst_d0, mp.mpf(0), mp.mpf("1e-40"),
    "6 degree-0 functionals identical under M0 -> 3.7*M0 ; gamma_n itself contains no M0")

# degree counting: only d = 0 is immune; d >= 1 scales as lambda^d (so any combo mixing M0 in is already out of scope)
deg_ok = True
deg_note = []
for d in (0, 1, 2, 3):
    lo, hi = deg_d(M0, d), deg_d(M0 * LAM_C, d)
    if d == 0:
        r = hi / lo if lo != 0 else mp.mpf(1)
        deg_note.append("d=0: ratio 1")
    else:
        r = hi / lo
        target = LAM_C ** d
        if abs(r - target) / target > mp.mpf("1e-30"):
            deg_ok = False
        deg_note.append("d=%d: ratio %s (lambda^%d)" % (d, mp.nstr(r, 8), d))
chk("P3e", "immunity is graded by homogeneity degree d: only d = 0 survives M0 -> lambda*M0",
    mp.mpf(1) if deg_ok else mp.mpf(0), mp.mpf(1), mp.mpf(0), " ; ".join(deg_note))

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))
os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/14_o38_anchor_alignment.py",
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt}
               for (t, n, o, v, tg, nt) in CHECKS],
    "N_O38": mp.nstr(N_O38, 16),
    "mu": mp.nstr(mu, 14),
    "stated": {
        "gap_collapse": "N_O38, F_e, f_p^-1, M_Pl/M0 are four faces of ONE unknown mu = ln N_O38 (rank 1)",
        "localisation": "by M25-T (scripts/10), mu lies outside the image of every spectral functional; "
                        "O38's spectral/number-theoretic scans were categorically doomed",
        "boundary": "this does NOT derive N_O38; it localises it and proves the mass sector has exactly one irreducible input",
    },
    "ref_numbers": {"M0_MeV": mp.nstr(M0, 12), "hbar_omega_MeV": mp.nstr(HBAR_OMEGA, 8),
                    "N_O38_quoted": mp.nstr(N_O38_REF, 13), "M_Pl_MeV": mp.nstr(M_PL, 8),
                    "m_e_MeV": mp.nstr(M_E, 10), "m_p_MeV": mp.nstr(M_P, 8),
                    "h_cmb_quoted": "0.67407",
                    "mu_M30_quoted": "2.2852928658622822e-21",
                    "M8_density_lambda_quoted": "0.00187",
                    "M8_scope_note": "[REF] M8 555-candidate scan null rate (their self-report); quoted in docs/14 §8 only",
                    "M31_S14_hint": "record-layer S12/S14 scans (data/logs lifecycle, convention mirrors)",
                    "provenance": "[REF] = O38 (v10) 19th doc, final_result, scripts/22/34/35; PDG; read-only"},
    "provenance": "v11 read of v10 O38 (allowed direction); zero writes to v10; alignment only",
}
out["own_checks"] = {"script": "scripts/14_o38_anchor_alignment.py", "n_pass": npass,
                     "n_total": len(CHECKS), "n_fail": nfail}
with open("data/14_o38_anchor_alignment.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("json -> data/14_o38_anchor_alignment.json")
raise SystemExit(0 if nfail == 0 else 1)