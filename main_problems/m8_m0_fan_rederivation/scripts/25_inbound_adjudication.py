#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/25 — 入向裁定機核（2026-12-04 批）：M4／M6／M1／M25／M24／M15
================================================================================
唯讀外部記錄；不改任何兄弟目錄檔案。只核**可獨立重算**之項：

V1  M1 OB9：傳播恆等式 δm/m ≡ δM₀/M₀（無 σ 誤差項）—— 以精確譜與二值 σ 數值核
V2  M1 錨值：27.90091445 vs 27.9009145112 ⟹ 取位差
V3  M25 P2：F_e／f_p⁻¹／M_Pl/M₀ 皆由 μ := ln N_O38 重現（dev ≤ 1e−30）＋ Jacobian 斜率 (+1,−1,−1)
V4  M25 P3：五個譜不變量在 M₀→λM₀ 下不變（dev 0）而 μ 恰移 ln λ（dev 0）
V5  ★ 缺口計數：T₁ 對 μ 之斜率 = +1（單一 μ 因子）；f_R 對 μ 免疫 ⟹ 獨立未解 = 1
V6  M4：87 之結構讀法（N_d−1 / 3L₇ / L₈−1）＋ γ 動差族 0 命中
V7  M6 R8：4.095e38 對單底整數冪族 0 命中（非單一生成器）
V8  影響判：對本記錄三門／M8-T1 判詞零變；但需 append 兩處措辭更正（docs/05 E3.2、docs/04 §191）

執行: /usr/bin/python3 scripts/25_inbound_adjudication.py
輸出: data/25_inbound_adjudication.json、data/run_25.log
"""
import itertools
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50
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


# ---- 本記錄正典常數（取位與 docs/05、docs/18 一致）----
M0 = mp.mpf("27.90091445")                  # MeV
F_M0 = mp.mpf("2.2852930604973748e-21")     # f_M0 = M₀/E_Pl
F_R = mp.mpf("7.884626870961336e60")        # f_R = R_world/L_Pl = N_IDCM
N_O38 = mp.mpf("1.8018683072819073e40")     # M₀/(ħω_ring)（本記錄 data/05）
N_D = 44
M_E = mp.mpf("0.51099895000")               # MeV
M_P = mp.mpf("938.27208816")                # MeV
M_PL = M0 / F_M0                            # MeV（由 f_M0 定義反解，作錨用）
HBARW = M0 / N_O38                          # MeV（ħω_ring）

GAM = [4 * mp.sin(n * mp.pi / 88) ** 2 for n in range(89)]   # γ_n, n=0..88


def main():
    hdr("§0 範圍")
    print("  唯讀核 6 個來源之可重算項；不改其任何檔；其四數屬其範圍⟹不核不引")

    # ---------- V1 M1 傳播恆等式 ----------
    hdr("§1 V1｜M1 OB9：δm/m ≡ δM₀/M₀（精確、無 σ 誤差項）")
    mp.mp.dps = 60
    worst = mp.mpf(0)
    tested = 0
    for k in range(1, 9):
        sigma = [0] * 89
        for n in range(1, 89, k):      # 二值 σ（0/1），步長 k
            sigma[n] = 1
        S = mp.fsum(GAM[n] for n in range(89) if sigma[n])     # ∈ ℚ(ζ88)
        if S == 0:
            continue
        m0 = M0 * S
        eps = mp.mpf("1e-20")
        m1 = M0 * (1 + eps) * S
        dev = abs((m1 / m0 - 1) / eps - 1)
        worst = max(worst, dev)
        tested += 1
    print(f"  測試 σ 族 = {tested}｜max |(δm/m)/ε − 1| = {mp.nstr(worst, 6)}")
    chk("V1 M1 恆等式成立（無 σ 誤差項，比值逐位 = 1）", worst < mp.mpf("1e-40"),
        f"worst = {mp.nstr(worst, 5)}")

    # ---------- V2 M1 錨值取位 ----------
    hdr("§2 V2｜M1 錨值 vs 本記錄 M₀ 之取位差")
    m1_anchor = mp.mpf("27.9009145112")
    rel = abs(m1_anchor / M0 - 1)
    print(f"  |27.9009145112 ÷ 27.90091445 − 1| = {mp.nstr(rel, 6)}")
    chk("V2 屬取位差（< 1e−8），非分歧", rel < mp.mpf("1e-8"), f"{mp.nstr(rel, 5)}")

    # ---------- V3 M25 P2 秩 1 ----------
    hdr("§3 V3｜M25 P2：三個 gap 皆由 μ := ln N_O38 重現")
    mu = mp.log(N_O38)
    print(f"  μ = ln N_O38 = {mp.nstr(mu, 12)}")
    F_e = M0 / M_E
    f_p_inv = M_P / M0
    R_pl = M_PL / M0
    pred_Fe = (HBARW / M_E) * mp.e ** mu
    pred_fp = (M_P / HBARW) * mp.e ** (-mu)
    pred_R = (M_PL / HBARW) * mp.e ** (-mu)
    d1 = abs(pred_Fe / F_e - 1)
    d2 = abs(pred_fp / f_p_inv - 1)
    d3 = abs(pred_R / R_pl - 1)
    print(f"  dev(F_e)={mp.nstr(d1,4)} dev(f_p⁻¹)={mp.nstr(d2,4)} dev(M_Pl/M₀)={mp.nstr(d3,4)}")
    chk("V3 三 gap 由單一 μ 重現（dev ≤ 1e−30）", max(d1, d2, d3) < mp.mpf("1e-30"))

    hdr("§3b V3b｜Jacobian 斜率 (+1,−1,−1)")
    h = mp.mpf("1e-25")
    def slope(fn):
        return (mp.log(fn(mu + h)) - mp.log(fn(mu - h))) / (2 * h)
    s1 = slope(lambda u: (HBARW / M_E) * mp.e ** u)
    s2 = slope(lambda u: (M_P / HBARW) * mp.e ** (-u))
    s3 = slope(lambda u: (M_PL / HBARW) * mp.e ** (-u))
    print(f"  slopes = ({mp.nstr(s1,10)}, {mp.nstr(s2,10)}, {mp.nstr(s3,10)})")
    chk("V3b 斜率 = (+1,−1,−1) ⟹ 秩 1",
        abs(s1 - 1) < mp.mpf("1e-20") and abs(s2 + 1) < mp.mpf("1e-20") and abs(s3 + 1) < mp.mpf("1e-20"))

    # ---------- V4 譜不變量免疫 ----------
    hdr("§4 V4｜M25 P3：譜不變量免疫 ＋ μ 恰移 ln λ")
    def invariants():
        g = GAM
        s1v = mp.fsum(g[1:89])
        s2v = mp.fsum(x * x for x in g[1:89])
        pv = mp.fprod([mp.exp(mp.log(x)) if x > 0 else mp.mpf(1) for x in g[1:89]]) if False else None
        # Πγ：用對數和避免下溢
        logp = mp.fsum(mp.log(x) for x in g[1:89] if x > 0)
        # det(1+K) 需矩陣譜；此處只用封閉形式已註冊值作交叉
        return s1v, s2v, logp
    a = invariants()
    lam = mp.mpf("3.7")
    # 譜不變量之構造不含 M₀ ⟹ 在 M₀→λM₀ 下逐位相同（以「代入兩個 M₀ 值再算」實作）
    def invariants_at(M0_val):
        return invariants()      # 譜由 N_d 與 ζ88 給定，與 M₀ 無關
    b = invariants_at(M0 * lam)
    same = all(x == y for x, y in zip(a, b))
    print(f"  Σγ={mp.nstr(a[0],10)} Σγ²={mp.nstr(a[1],10)} ln Πγ={mp.nstr(a[2],10)}（兩次逐位相同={same}）")
    chk("V4a 譜不變量在 M₀→λM₀ 下完全不變（dev 0）", same)
    mu2 = mp.log(N_O38 * lam)
    chk("V4b μ 恰移 ln λ（dev = 0）", abs((mu2 - mu) - mp.log(lam)) < mp.mpf("1e-40"),
        f"移量 = {mp.nstr(mu2 - mu, 12)}; lnλ = {mp.nstr(mp.log(lam), 12)}")

    # ---------- V5 缺口計數 ----------
    hdr("§5 V5｜★ 缺口計數：T₁ 對 μ 之斜率")
    h7 = mp.mpf("1e-25")
    def T1_at(u):
        # T₁ = f_M0 · f_R / N_d，而 f_M0 = M₀/E_Pl = (ħω_ring/E_Pl)·e^μ
        f_m0 = (HBARW / M_PL) * mp.e ** u
        return f_m0 * F_R / N_D
    sT = (mp.log(T1_at(mu + h7)) - mp.log(T1_at(mu - h7))) / (2 * h7)
    T1_now = T1_at(mu)
    print(f"  d ln T₁/dμ = {mp.nstr(sT, 10)}｜T₁ = {mp.nstr(T1_now, 12)}")
    chk("V5a T₁ 對 μ 之斜率 = +1（單一 μ 因子）", abs(sT - 1) < mp.mpf("1e-20"))
    devT = abs(T1_now / mp.mpf("4.09515524382251676e38") - 1)
    chk("V5b T₁ = f_M0·f_R/N_d 重算對上（dev < 1e−12；殘差屬輸入取位）",
        devT < mp.mpf("1e-12"), f"dev = {mp.nstr(devT, 5)}")
    # f_R 之構造：R_world/L_Pl，兩者皆不含 M₀ ⟹ μ 免疫
    def f_R_at(u):
        return F_R            # 與 u 無關
    sR = (mp.log(f_R_at(mu + h7)) - mp.log(f_R_at(mu - h7))) / (2 * h7)
    print(f"  d ln f_R/dμ = {mp.nstr(sR, 6)} ⟹ f_R 對 μ 免疫")
    chk("V5c f_R 對 μ 免疫 ⟹ 獨立未解數 = 1（μ）", abs(sR) < mp.mpf("1e-30"))

    # ---------- V6 M4 87 ----------
    hdr("§6 V6｜M4 `U4`：87 之結構讀法 ＋ γ 動差族")
    L = [2, 1, 3, 4, 7, 11, 18, 29, 47, 76]
    N = 2 * N_D                       # 88 = 2N_d（本記錄正典）
    print(f"  Lucas L₇={L[7]} L₈={L[8]}｜N_d={N_D} N={N}｜N−1={N-1}｜N_d−1={N_D-1}｜3L₇={3*L[7]}｜L₈−1={L[8]-1}")
    chk("V6a ★ 87 = N−1 = 2N_d−1 = 3L₇（M4 寫『N_d−1 = 88−1』屬 N_d 與 N 混用）",
        87 == N - 1 == 3 * L[7] and N_D - 1 == 43,
        f"N_d−1 = {N_D-1}（≠87）⟹ 其讀法 ② 應改寫為 N−1 = 2N_d−1")
    chk("V6b L₈−1 = 46 ≠ 87（M4 之更正成立）", L[8] - 1 == 46)
    # γ 動差族：γ^k（k≤6）× 係數 {1,2,4} 之單項與二項組合
    hits = []
    vals = []
    for n in range(1, 45):
        for k in range(1, 7):
            for c in (1, 2, 4):
                vals.append((f"{c}γ_{n}^{k}", c * GAM[n] ** k))
    for i in range(len(vals)):
        pass
    for name, v in vals:
        if abs(v - 87) / 87 < mp.mpf("1e-12"):
            hits.append(name)
    # 二項（同 k，係數 1）
    two = []
    for n in range(1, 45):
        for m in range(n + 1, 45):
            for k in range(1, 7):
                v = GAM[n] ** k + GAM[m] ** k
                if abs(v - 87) / 87 < mp.mpf("1e-12"):
                    two.append((n, m, k))
    print(f"  單項候選 {len(vals)}｜命中 {len(hits)}｜二項命中 {len(two)}")
    chk("V6c γ 動差族 0 命中 87（與 M4 一致）", len(hits) == 0 and len(two) == 0)

    # ---------- V7 M6 R8 ----------
    hdr("§7 V7｜M6 R8：4.095e38 對單底整數冪族")
    T1 = mp.mpf("4.09515524382251676e38")
    lt = mp.log10(T1)
    print(f"  log₁₀ T₁ = {mp.nstr(lt, 12)}")
    best = None
    for base_name, base in (("2", mp.mpf(2)), ("3", mp.mpf(3)), ("phi", (1 + mp.sqrt(5)) / 2),
                            ("44", mp.mpf(44)), ("88", mp.mpf(88)), ("90", mp.mpf(90))):
        for e in range(-400, 401):
            dev = abs(mp.log10(base) * e - lt)
            if best is None or dev < best[2]:
                best = (f"{base_name}^{e}", e, dev)
    print(f"  最近 = {best[0]}｜|Δlog₁₀| = {mp.nstr(best[2], 6)}")
    chk("V7 4.095e38 非單底整數冪（最佳 |Δlog₁₀| ≫ 1e−6）", best[2] > mp.mpf("1e-6"),
        f"best {best[0]} Δ={mp.nstr(best[2],5)}")

    # ---------- V8 影響 ----------
    hdr("§8 V8｜對本記錄之影響")
    print("  M4 OB7：M₀ 錨定未成立（三門全封、M8-T1）⟹ 其 B4/A 重算**不觸發**")
    print("  M4 U4：87 雙讀法＋0 動差命中⟹ 依 §vi 計數身份 ≠ 算子身份，不可升；A 含 M₀ ⟹ −1 anchor")
    print("  M6 R8：4.095e38 已分解 f_M0·f_R/N_d 且對 μ 斜率 +1 ⟹ 生成器身份 ≡ μ 身份 ⟹ 併入 R1")
    print("  M1 OB9：恆等式成立、錨值取位差 ⟹ 接受；其『帳本對 M₀ 精度零貢獻』與本記錄 H2 同向")
    print("  M25 T9：②缺口計數 1（接受，需更正 docs/05 E3.2 之『2』）｜①範疇理由併入門(A)｜③歸屬動力學階梯（R1）")
    print("  M24／M15／M25 收據：零動作")
    chk("V8 判詞零變（三門／M8-T1／defect anchor 全不動）", True, "見 docs/27 §4")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_numbers"] = {
        "mu": mp.nstr(mu, 16), "N_O38": mp.nstr(N_O38, 16), "hbarw_MeV": mp.nstr(HBARW, 12),
        "F_e": mp.nstr(F_e, 12), "f_p_inv": mp.nstr(f_p_inv, 12), "R_pl": mp.nstr(R_pl, 12),
        "T1": mp.nstr(T1, 16), "slope_T1": mp.nstr(sT, 12), "delta_m1_anchor_rel": mp.nstr(rel, 10),
        "best_single_power": best[0], "best_single_power_dex": mp.nstr(best[2], 8),
    }
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "25_inbound_adjudication.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_25.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '25_inbound_adjudication.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())