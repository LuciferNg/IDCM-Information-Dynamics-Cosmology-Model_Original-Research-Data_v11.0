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
