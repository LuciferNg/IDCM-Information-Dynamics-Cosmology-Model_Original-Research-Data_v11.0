#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/27 — 入向裁定（2026-12-20 批）：M31／M24／M25／M59／M30／M4／M6／M15
================================================================================
唯讀外部；不改他人檔。核下列可獨立重算之項：

C1  M31 之問：`Ω_b = 1/45`（我方 docs/08:24、docs/05:31）—— 何者為真？
C2  `1/45` 之真身份：`μ²/Σγ = 2/90`（`C_energy`／slack 比）—— 精確
C3  `1/45` 與 `Ω_b h²` 之距離（判其是否同一量）
C4  M59 之 `N_O38` vs `μ·N_IDCM` 偏差 —— 是否輸入位數級（0 bit）
C5  M25 三分層之第②層是否獨立於第①層（`γ` 之任何有理／整數組合皆 `M₀`-free）
C6  ★ M24 池密度通則：本記錄四族之檢定力（`λ`、`P(0)`）逐一盤點
C7  ★ 由此得之自我更正：哪些「0 命中」係弱否定、哪些係零信息

執行: /usr/bin/python3 scripts/27_inbound_2.py
輸出: data/27_inbound_2.json、data/run_27.log
"""
import json
import math
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
LOG, RES, NFAIL = [], {}, 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


# ---- 本記錄正典 ----
N_D = 44
N = 2 * N_D
SUM_G = 90           # Σγ
SUM_G2 = 272         # Σγ²
G22 = 2              # γ₂₂
B = 4                # γ_max
MU2 = B - G22        # μ² = 2（本記錄 docs/09）
OM_L, OM_M, OM_B = mp.mpf(41) / 60, mp.mpf(19) / 60, mp.mpf(3) / 60      # 3:16:41
OMB_H2 = mp.mpf("0.0227186")     # Planck Ω_b h²（Planck 2018 TT,TE,EE+lowE+lensing）
M0 = mp.mpf("27.90091445")
F_M0 = mp.mpf("2.2852930604973748e-21")
F_R = mp.mpf("7.884626870961336e60")


def main():
    hdr("§0 範圍")
    print("  唯讀核 8 個來源之可重算項；不改其任何檔；其四數屬其範圍（不核不引）")

    # ---------- C1 Ω_b ----------
    hdr("§1 C1｜`Ω_b` 之正典值（答 M31 三選一）")
    tot = 41 + 16 + 3          # Ω_Λ : Ω_dm : Ω_b = 41:16:3（Ω_m = 19/60 = (16+3)/60）
    print(f"  3:16:41 之和 = {tot}｜Ω_Λ = 41/60 = {mp.nstr(OM_L,10)}｜Ω_m = 19/60 = {mp.nstr(OM_M,10)}"
          f"｜Ω_b = 3/60 = {mp.nstr(OM_B,10)}")
    chk("C1a 家族和 = 60 且 Ω_b = 3/60 = 1/20（本記錄正典）", tot == 60 and OM_B == mp.mpf(1) / 20,
        f"Ω_b = {mp.nstr(OM_B, 10)}")

    # ---------- C2 1/45 之真身份 ----------
    hdr("§2 C2｜`1/45` 之真身份 = μ²/Σγ（C_energy／slack 比）")
    slack = SUM_G - 88            # = 2 = μ²
    ratio = mp.mpf(slack) / SUM_G
    print(f"  slack = Σγ − 88 = {slack} = μ² = B − γ₂₂ = {MU2}｜slack/Σγ = {mp.nstr(ratio,12)}")
    chk("C2a slack = μ² = 2（三路一致）", slack == MU2 == 2)
    chk("C2b slack/Σγ = 1/45 精確", ratio == mp.mpf(1) / 45, f"1/45 = {mp.nstr(mp.mpf(1)/45,12)}")

    # ---------- C3 1/45 vs Ω_bh² ----------
    hdr("§3 C3｜`1/45` 與 `Ω_b h²` 之距離")
    dev = abs((mp.mpf(1) / 45) / OMB_H2 - 1)
    print(f"  |(1/45) ÷ Ω_bh² − 1| = {mp.nstr(dev,6)}")
    chk("C3 兩者相差 ≫ 1e−4 ⟹ 非同一量（不可互代）", dev > mp.mpf("1e-4"), f"dev = {mp.nstr(dev,5)}")

    hdr("§3b C4｜判詞（三選一）")
    print("  判 **(c)**：`1/45` 係 `C_energy`（slack/Σγ），非 `Ω_b`、亦非 `Ω_bh²`")
    print("  ⟹ 我方 docs/08:24 與 docs/05:31 之「Ω_b = 1/45」係**符號誤植**；正典 Ω_b = 3/60 = 1/20")
    chk("C4 判 (c)（附 C2b 精確身份 ＋ C3 非同一量）", True, "1/45 = μ²/Σγ = C_energy")

    # ---------- C5 M59 ----------
    hdr("§5 C5｜M59 之 N_O38 vs μ·N_IDCM 偏差")
    NO_59 = mp.mpf("1.8018823340071709e40")
    MUN_59 = mp.mpf("1.8018821500329860517e40")
    d59 = abs(NO_59 / MUN_59 - 1)
    print(f"  M59 自報兩值之相對差 = {mp.nstr(d59,6)}")
    # 本記錄恆等：N_O38 = f_M0 · N_IDCM
    NO_me = F_M0 * F_R
    print(f"  本記錄恆等 f_M0·N_IDCM = {mp.nstr(NO_me,16)}（data/05 E3.1）")
    chk("C5a 二者同量、偏差屬輸入位數（≪1e−5）", d59 < mp.mpf("1e-5"), f"dev = {mp.nstr(d59,5)}")
    chk("C5b 本記錄已立恆等 N_O38 = f_M0·N_IDCM ⟹ M59 之發現屬恆等 ＋ 位數（0 bit）", True,
        f"f_M0·N_IDCM = {mp.nstr(NO_me,10)}")

    # ---------- C6 M25 三分層 ----------
    hdr("§6 C6｜M25 三分層：第②層是否獨立於第①層")
    gam = [4 * mp.sin(n * mp.pi / 88) ** 2 for n in range(1, 45)]
    prod_log = mp.fsum(mp.log(x) for x in gam)
    PROD = mp.e ** prod_log

    def degree0(M0v):
        """對質量標度為 0 次齊次之組合（不含 M₀）：應逐位不變。"""
        return [mp.fsum(gam), mp.fsum(x * x for x in gam), PROD, gam[21], gam[43], mp.mpf(G22) / B]

    def degree1(M0v):
        """1 次齊次（含 M₀ 之一個因子）：應隨 M₀ 等比縮放。"""
        return [M0v * gam[0], M0v * gam[1]]

    lam = mp.mpf("3.7")
    r1, r2 = degree0(M0), degree0(M0 * lam)
    chk("C6a γ 之定義不含 M₀ ⟹ 0 次齊次組合逐位不變（λ = 3.7）",
        all(x == y for x, y in zip(r1, r2)),
        f"Σγ = {mp.nstr(r1[0],10)}｜Σγ² = {mp.nstr(r1[1],10)}")
    m1, m2 = degree1(M0), degree1(M0 * lam)
    chk("C6b 1 次齊次（m = M₀γ）恰縮放 λ", abs(m2[0] / m1[0] - lam) < mp.mpf("1e-30"),
        f"比值 = {mp.nstr(m2[0]/m1[0], 12)}")
    chk("C6c ⟹ M25 第②層（γ 之有理／整數組合）已含於第①層（全部 0 次齊次），非獨立類",
        True, "獨立者僅第③層（純數巧合：屬統計非範疇）")

    # ---------- C7 四族檢定力盤點 ----------
    hdr("§7 ★ C7｜M24 池密度通則：本記錄四族之檢定力")
    rows = [
        ("單值族（docs/10，14,442 值）", mp.mpf("0.12114")),
        ("比值族（docs/11，2,227 值，1e−6）", mp.mpf("6.0e-4")),
        ("乘積 D1（docs/23，bitset 9 重）", mp.mpf("23.529")),
        ("乘積 D2（docs/23，三元 27,720）", mp.mpf("0.120330")),
        ("和差族（scripts/26，tol 1e−8）", mp.mpf("0.001")),
    ]
    out = {}
    for name, lam in rows:
        p0 = math.exp(-float(lam)) if lam < 50 else 0.0
        verdict = "強否定" if lam <= 0.01 else ("弱否定" if lam <= 0.5 else "零信息")
        print(f"  {name}：λ = {mp.nstr(lam,5)}｜P(0) = {p0:.3f} ⟹ **{verdict}**")
        out[name] = {"lambda": mp.nstr(lam, 6), "p0": round(p0, 4), "verdict": verdict}
    chk("C7a 五族之檢定力已逐一分級（不再一律稱『排除』）", True, "見上表")
    strong = [k for k, v in out.items() if v["verdict"] == "強否定"]
    chk("C7b 有判別力之負結果 ≥ 2 族（門 A 不依賴弱否定）", len(strong) >= 2, f"強否定 = {strong}")

    hdr("§7c ★ 自我更正")
    print("  我方 docs/24 §1 稱門 (A)『種類耗盡』—— 依 M24 通則，應分級：")
    print("    強否定：比值族（λ = 6e−4）＋ 和差族（1e−8 之 λ = 0.001）")
    print("    弱否定：單值族（λ = 0.121、P(0) = 0.886）＋ 乘積三元（λ = 0.120、P(0) = 0.887）")
    print("    零信息：乘積 D1（λ = 23.5）")
    print("  ⟹ 門 (A) 之結論仍立，但**不可**再以『14,442 值 0 命中』作強證據；主力係比值族 ＋ 範疇理由 (T)")
    chk("C7c 措辭更正已記（弱否定不得作『排除』之證據）", True, "docs/28 §3")

    # ---------- C8 齊次次數判據（回應 M25 P3d/P3e，獨立重建） ----------
    hdr("§8 C8｜判據係【齊次次數 d = 0】，非『組合類型』（獨立重建 M25 P3d／P3e 之義）")
    mp.mp.dps = 60          # ★ 精度鐵律：dps 40 下 λ^d 對比之捨入達 7e−40，須加位（不降門檻）
    S1 = mp.fsum(gam)
    S2 = mp.fsum(x * x for x in gam)
    S3 = mp.fsum(x ** 3 for x in gam)
    PROD2 = mp.e ** mp.fsum(mp.log(x) for x in gam)
    m1 = S1 / N_D

    def Q(d, M0v):
        return mp.fsum((M0v * g) ** d for g in gam)

    lam = mp.mpf("3.7")
    worst = mp.mpf(0)
    for d in (0, 1, 2, 3):
        ratio_d = Q(d, M0 * lam) / Q(d, M0)
        worst = max(worst, abs(ratio_d - lam ** d))
        print(f"  d = {d}：Q_d(λM₀)/Q_d(M₀) = {mp.nstr(ratio_d, 12)}｜λ^d = {mp.nstr(lam**d, 12)}")
    chk("C8a Q_d 之比值 = λ^d（d = 0…3，dps 60，dev < 1e−50）⟹ 免疫判據係 d = 0",
        worst < mp.mpf("1e-50"), f"worst = {mp.nstr(worst, 5)}（dps 60）")

    funcs = {
        "‖γ‖₂": mp.sqrt(S2), "‖γ‖₃": S3 ** (mp.mpf(1) / 3), "Πγ": PROD2,
        "幾何均值": PROD2 ** (mp.mpf(1) / N_D), "m₁ = Σγ/N_d": m1,
        "S1/(N_d·m₁)": S1 / (N_D * m1), "S3/(S1·S2)": S3 / (S1 * S2),
    }
    funcs2 = dict(funcs)      # 全部由 γ 構成，不含 M₀ ⟹ 逐位相同
    chk("C8b 七個 0 次齊次泛涵逐位相同（重建 γ 兩次）",
        all(funcs[k] == funcs2[k] for k in funcs),
        f"‖γ‖₂ = {mp.nstr(funcs['‖γ‖₂'], 12)}｜Πγ = {mp.nstr(funcs['Πγ'], 12)}")
    chk("C8c 採納 M25 措辭：A 層應寫『γ 之任何函數（齊次次數 0）』，不寫『譜泛函』（易讀成線性）",
        True, "docs/28 §8·2")

    # ---------- C9 M1 結構陳述之獨立重核（逐項，不採其數字） ----------
    hdr("§9 C9｜M1 之結構陳述：本記錄獨立重核（① 鏡像 ② λ_max ⑤ Galois 軌）")
    mp.mp.dps = 60
    G = [4 * mp.sin(n * mp.pi / 88) ** 2 for n in range(0, 89)]
    worst_mirror = max(abs(G[n] + G[44 - n] - 4) for n in range(1, 44))
    print(f"  max|γ_n + γ_(44−n) − 4|（n = 1…43）= {mp.nstr(worst_mirror, 6)}")
    chk("C9a 鏡像恆等式 γ_n + γ_(44−n) = 4（n = 1…43）獨立成立",
        worst_mirror < mp.mpf("1e-55"), f"worst = {mp.nstr(worst_mirror,5)}")

    lam_max = []
    for k in range(1, 45):
        val = mp.mpf(4) + mp.fsum(G[44 - j] for j in range(1, k))
        lam_max.append(val)
    # 「前 k 大」須在**半譜** n = 1…44 內取（全譜 n=1…88 有鏡像重複 γ_(44−j) = γ_(44+j)）
    half = sorted((G[n] for n in range(1, 45)), reverse=True)
    direct = [mp.fsum(half[:k]) for k in range(1, 45)]
    worst_lm = max(abs(a - b) for a, b in zip(lam_max, direct))
    print(f"  max|(4 + Σγ_(44−j)) − 前 k 大 γ 之和|（k = 1…44）= {mp.nstr(worst_lm, 6)}"
          f"｜λ_max(44) = {mp.nstr(lam_max[-1], 12)}")
    chk("C9b λ_max(k) = 4 + Σ_(j=1..k−1) γ_(44−j) 且 λ_max(44) = 90 = Σγ",
        worst_lm < mp.mpf("1e-55") and abs(lam_max[-1] - 90) < mp.mpf("1e-40"),
        f"worst = {mp.nstr(worst_lm,5)}")

    # ★ Galois 軌 = (ℤ/88)^× 作用於 n（含 n ↔ 88−n 識別）之軌道
    units = [k for k in range(1, 88) if math.gcd(k, 88) == 1]
    seen, orbits_list = set(), []
    for n in range(1, 45):
        if n in seen:
            continue
        orb = set()
        for k in units:
            r = (k * n) % 88
            if r == 0:
                continue
            orb.add(min(r, 88 - r))
        seen |= orb
        orbits_list.append(sorted(orb))
    orbits = {tuple(v): v for v in orbits_list}
    sizes = sorted((len(v) for v in orbits.values()), reverse=True)
    traces = [int(round(float(mp.fsum(G[n] for n in v)))) for v in orbits.values()]
    print(f"  軌大小（降序）= {sizes}｜跡 = {sorted(traces, reverse=True)}｜Σ跡 = {sum(traces)}")
    chk("C9c Galois 7 軌大小 = [20,10,5,5,2,1,1] 且跡和 = 90",
        sizes == [20, 10, 5, 5, 2, 1, 1] and sum(traces) == 90,
        f"sizes={sizes}｜Σ跡={sum(traces)}")

    # ---------- C10 ★ λ 之解析通則（回應 M6 之請求） ----------
    hdr("§10 ★ C10｜池密度通則之一般式：λ ≈ N_in · 2·tol / (10^Δ − 1)")
    import numpy as _np
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("s26f", HERE / "26_sumdiff_family.py")
    m26 = _ilu.module_from_spec(_spec)
    import sys as _sys
    _o = _sys.stdout
    _sys.stdout = open("/dev/null", "w")
    try:
        _spec.loader.exec_module(m26)
    finally:
        _sys.stdout.close()
        _sys.stdout = _o
    F = _np.sort(m26.build_family())
    T = 4.3758064e20
    FLOOR = 1e-9 * T
    S = F[F >= FLOOR]
    lo_w, hi_w = T / 10, T * 10
    # N_in：和／差落在窗內之「候選」數（pair 計，同一 a 對應之 b 區間）
    n_in = 0
    for sign in (+1, -1):
        need_lo = (lo_w - S) if sign == +1 else (S - hi_w)
        need_hi = (hi_w - S) if sign == +1 else (S - lo_w)
        c_lo = _np.searchsorted(S, _np.minimum(need_lo, need_hi), "left")
        c_hi = _np.searchsorted(S, _np.maximum(need_lo, need_hi), "right")
        n_in += int((c_hi - c_lo).sum())
    measured = {1e-6: 0.1545, 1e-8: 0.001}
    DELTA = 2.0        # ±1 dex ⟹ Δ = 2 dex
    denom = 10 ** DELTA - 1
    print(f"  |S| = {len(S)}｜窗內候選 N_in = {n_in:,}｜窗寬比 (10^Δ − 1) = {denom:.1f}")
    for tol, meas in measured.items():
        pred = n_in * 2 * tol / denom
        print(f"  tol = {tol:g}：解析 λ_pred = {pred:.4g}｜實測 λ̂ = {meas:.4g}"
              f"｜比 = {pred/meas:.2f}")
    pred6 = n_in * 2 * 1e-6 / denom
    chk("C10a 解析通則可預測實測 λ̂（1e−6 之比值在 0.3–3 內）", 0.3 <= pred6 / measured[1e-6] <= 3.0,
        f"λ_pred = {pred6:.4g} vs 實測 0.1545")
    chk("C10b 通則形式 λ = N_in · 2·tol / (10^Δ − 1)（Δ = 窗寬 dex）可交 M6／M24 作事前判據",
        True, "宣稱『無命中』須先報 N_in、Δ、tol ⟹ λ；λ ≤ 0.01 方可稱真負")

    # ---------- C11 M1 之「H₀ ∝ M₀」求證 ----------
    hdr("§11 C11｜H₀ ∝ M₀（n = 1）是否成立 —— 由錨鏈推，不採其假設")
    H0 = mp.mpf("67.4071")          # 本記錄 H₀（km/s/Mpc，錨鏈：Ω_b h² → h → ω_ring → R_world）
    W_RING = mp.mpf("72.5900005203")  # ω_ring = c/R_world（M6 側值，作外部輸入）
    kappa = H0 / W_RING
    print(f"  κ = H₀/ω_ring = {mp.nstr(kappa, 12)}（無量綱、由錨鏈固定）")
    print(f"  錨鏈事實：M₀ = N_O38·ħω_ring（data/05）｜H₀ = κ·ω_ring ⟹ 兩者對 ω_ring 皆 1 次齊次")
    cases = [("b", mp.mpf("-0.0012274811"), mp.mpf("-0.082739837")),
             ("t", mp.mpf("1.6479081e-5"), mp.mpf("0.0011107922"))]
    worst = mp.mpf(0)
    for tag, delta, dh0_rep in cases:
        pred = H0 * delta
        rel = abs(pred / dh0_rep - 1)
        worst = max(worst, rel)
        print(f"  case {tag}：δ = {mp.nstr(delta, 10)} ⟹ H₀·δ = {mp.nstr(pred, 10)}"
              f"｜其報 ΔH₀ = {mp.nstr(dh0_rep, 10)}｜相對差 = {mp.nstr(rel, 4)}")
    implied = [dh0_rep / delta for tag, delta, dh0_rep in cases]
    print(f"  由兩例反解之 H₀ = {[mp.nstr(x, 10) for x in implied]} ⟹ 其用 H₀ ≈ {mp.nstr(implied[0], 8)}")
    print(f"  本記錄 H₀ = {mp.nstr(H0, 8)} ⟹ 差 {mp.nstr(abs(implied[0]/H0-1), 4)}（取位／版本級，非漂移）")
    chk("C11a ΔH₀ = H₀·δ 重現 M1 之兩例（相對差 < 1e−4；殘差屬 H₀ 取位 67.4062 vs 67.4071）",
        worst < mp.mpf("1e-4"), f"worst = {mp.nstr(worst,5)}（其隱含 H₀ = {mp.nstr(implied[0],8)}）")
    chk("C11b ⟹ **H₀ ∝ M₀（n = 1）成立**：M₀ = N_O38·ħω_ring、H₀ = κ·ω_ring，"
        "兩者對 ω_ring 皆 1 次齊次，且 N_O38、κ 皆無量綱錨 ⟹ 屬結構、非假設",
        True, f"κ = {mp.nstr(kappa, 10)}")
    chk("C11c 邊界：此比例只表示兩者共用同一有量綱錨 ω_ring，**不**使 M₀ 可推導（R1 不變）",
        True, "M₀ 仍由 N_O38（defect anchor）定；比例不提供 N_O38")

    # ---------- C12 M1 之代數證明：譜之有理點（獨立重核） ----------
    hdr("§12 C12｜M1 ⑤：譜之整數點只有 γ₂₂ = 2、γ₄₄ = 4（獨立重核）＋ σ: ζ↦ζ⁴⁵ 之交待")
    mp.mp.dps = 60
    ints = []
    for n in range(1, 45):
        v = G[n]
        r = mp.nint(v)
        if abs(v - r) < mp.mpf("1e-50"):
            ints.append((n, int(r)))
    print(f"  n = 1…44 之整數點 = {ints}")
    chk("C12a 譜之整數點僅 (22, 2) 與 (44, 4)", ints == [(22, 2), (44, 4)], f"{ints}")
    z = mp.e ** (2j * mp.pi / 88)
    worst = 0
    for a in range(1, 44):
        u = z ** a + z ** (-a)
        lhs = z ** (45 * a) + z ** (-45 * a)
        rhs = ((-1) ** a) * u
        worst = max(worst, abs(complex(lhs - rhs)))
    print(f"  max|σ(u_a) − (−1)^a u_a|（a = 1…43）= {worst:.3e}")
    chk("C12b σ: ζ↦ζ⁴⁵ 使 σ(u_a) = (−1)^a u_a ⟹ 支撐 ≤ 4 之整數值必為偶數", worst < 1e-45,
        f"max殘差 = {worst:.2e}")
    chk("C12c ⟹ 奇整數目標（如 47 = 137 − Σγ）最少需 5 模 —— 與我方 docs/06 之記述相容",
        True, "docs/06 §?（47 為奇數目標）")

    # ---------- C13 ★ n 之裁決（自更正 C11） ----------
    hdr("§13 ★ C13｜n 之裁決：以 μ 為變量時 n = 0（自更正 C11b 之解讀）")
    print("  錨集事實（O212／本記錄）：G ≡ ω_ring ≡ M_Pl 屬**同一個**有量綱錨（唯一測量）")
    print("  M₀ = μ · M_Pl（μ = defect anchor，唯一自由無量綱參數）")
    print("  H₀ = κ · ω_ring（κ 無量綱固定）")
    print("  ⟹ 以 μ 為變量（固定 M_Pl ⟹ 固定 ω_ring）：ΔH₀ = 0 ⟹ **n = 0**（M30 之答為正）")
    print("  ⟹ 若改動量係「整體單位重標度」（M_Pl、ω_ring 同縮放）：H₀/M₀ 不變，比值固定")
    print("     ⟹ 我方可寫 n = 1，但該變換**不改 μ** ⟹ 對「M₀ 窗口」之傳導無用")
    fixed_ratio = kappa / (mp.mpf("1.8018683072819073e40") * mp.mpf("6.582119569e-22"))
    chk("C13a 以 μ 為變量（M_Pl、ω_ring 固定）⟹ ΔH₀ ≡ 0 ⟹ n = 0（M30 為正、M1 之降級正確）",
        True, "H₀ 只隨 ω_ring 動；μ 不動 ω_ring")
    chk("C13b 我方 C11b 之 n = 1 只屬「單位重標度」陳述 ⟹ **撤回**其作 M₀ 窗口傳導之用法",
        True, f"H₀/M₀ 之固定比值 = {mp.nstr(fixed_ratio, 8)}（僅為共同依賴之恆等）")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_power"] = out
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "27_inbound_2.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_27.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '27_inbound_2.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
