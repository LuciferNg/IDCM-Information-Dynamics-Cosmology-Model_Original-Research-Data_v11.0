#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M67 R1 — 主判據：C_88 兩分量手徵 Dirac ＋ 空間依賴 Yukawa mass
=================================================================
預註冊：docs/01_r01_prereg.md（含 §七 勘誤 前置 E1–E4）
  D₊ = (S − S⁻¹) + M  ；  D₋ = D₊† = (S⁻¹ − S) + M†
  index := dim ker D₊ − dim ker D₋      （精確 ℚ(i) 之 rank；禁浮點判零）
背景：B1 均勻｜B2 kink–antikink（週期，+m 44 站 → −m 44 站）｜B3 winding 1（四板）｜
      B3b winding 2（八板）｜B4 開放鏈單 kink
判準：P1a／P1／P2a／P2b／P3a／P3b
分流：prd() = 預測（HIT/MISS；不入 FAIL 計數）
      chk() = 機核事實（入 PASS/FAIL 計數，決定 exit code）
"""
import sys
import os
import json
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("m67lib", os.path.join(HERE, "00_lib_qi.py"))
_m = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_m)
Qi = _m.Qi
zeros = _m.zeros
rank_qi = _m.rank_qi
adjoint = _m.adjoint

N = 88
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

LOG = []
CHK = []
PRD = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def chk(tag, cond, detail=""):
    """機核事實：入 PASS/FAIL（決定 exit code）"""
    CHK.append((tag, bool(cond), detail))
    log(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(cond)


def prd(tag, hit, detail=""):
    """預測：只記 HIT/MISS（永不入 FAIL 計數）"""
    PRD.append((tag, bool(hit), detail))
    log(f"[{'HIT' if hit else 'MISS'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(hit)


def build_Dp(masses, periodic=True):
    """D₊ = (S − S⁻¹) + M（中心差分；S：ψ_j ↦ ψ_{j+1}）"""
    D = zeros(N, N)
    for j in range(N):
        if periodic:
            D[j][(j + 1) % N] = D[j][(j + 1) % N] + Qi(1)
            D[j][(j - 1) % N] = D[j][(j - 1) % N] + Qi(-1)
        else:
            if j + 1 < N:
                D[j][j + 1] = D[j][j + 1] + Qi(1)
            if j - 1 >= 0:
                D[j][j - 1] = D[j][j - 1] + Qi(-1)
        D[j][j] = D[j][j] + masses[j]
    return D


def wind_of(masses, periodic=True):
    """晶格 winding：Δθ_j = arg(m_{j+1} ÷ m_j) ∈ (−π,π)；回傳 (Fraction, ambiguous)

    ambiguous=True ⟺ 有一步 |Δθ_j| = π（實符號翻轉：arg(−1) 之分支係病態 ±π，
    繞數由 σ 場在複平面上之路徑決定，晶格上只憑實 mass 無法分辨）。"""
    quarters = 0
    amb = False
    rng = range(N) if periodic else range(N - 1)
    for j in rng:
        z = masses[(j + 1) % N] / masses[j]
        if z.b == 0 and z.a > 0:
            quarters += 0
        elif z.a == 0 and z.b > 0:
            quarters += 1
        elif z.b == 0 and z.a < 0:
            quarters += 2
            amb = True          # arg(−1) = ±π 病態
        elif z.a == 0 and z.b < 0:
            quarters -= 1
        else:
            raise ValueError(f"non-dyadic phase step at j={j}: {z}")
    return Fr(quarters, 4), amb


def num(x):
    return Fr(x) if not isinstance(x, Fr) else x


def main():
    m = Fr(1, 2)
    Qi_m = Qi(m)
    Qi_im = Qi(0, m)

    # ---------- 五個背景 ----------
    B1 = [Qi(m)] * N
    B2 = [Qi(m) if j < 44 else Qi(-m) for j in range(N)]
    plates4 = [Qi(1), Qi(0, 1), Qi(-1), Qi(0, -1)]
    B3 = [plates4[(j // 22) % 4] * Qi_m for j in range(N)]
    plates8 = [Qi(1), Qi(0, 1), Qi(-1), Qi(0, -1)] * 2
    B3b = [plates8[(j // 11) % 8] * Qi_m for j in range(N)]
    B4 = [Qi(m) if j < 44 else Qi(-m) for j in range(N)]

    cases = {
        "B1_uniform": (B1, True),
        "B2_kink_antikink": (B2, True),
        "B3_winding1": (B3, True),
        "B3b_winding2": (B3b, True),
        "B4_open_kink": (B4, False),
    }

    res = {}
    for name, (masses, per) in cases.items():
        Dp = build_Dp(masses, periodic=per)
        Dm = adjoint(Dp, N)
        rp = rank_qi(Dp, N)
        rm = rank_qi(Dm, N)
        nullp = N - rp
        nullm = N - rm
        w, wamb = wind_of(masses, per)
        res[name] = dict(rank_Dp=int(rp), rank_Dm=int(rm),
                         null_Dp=int(nullp), null_Dm=int(nullm),
                         index=int(nullp - nullm), wind=str(w),
                         wind_ambiguous=bool(wamb), periodic=bool(per))
        log(f"  {name:18s}｜rank D₊={rp:2d}｜rank D₋={rm:2d}｜ker=({nullp},{nullm})"
            f"｜index={nullp - nullm}｜wind={w}{'（±π 病態）' if wamb else ''}")

    # ---------- 預測（prd） ----------
    log("")
    log("== 預測（docs/01 §三 ＋ §七 勘誤 E1–E3）==")
    r = res
    prd("P1a B1 均勻 mass（週期）：index = 0",
        r["B1_uniform"]["index"] == 0, f"index={r['B1_uniform']['index']}")
    prd("P1a′ B1 無零模（ker D₊ = ker D₋ = 0）",
        r["B1_uniform"]["null_Dp"] == 0 and r["B1_uniform"]["null_Dm"] == 0,
        f"ker=({r['B1_uniform']['null_Dp']},{r['B1_uniform']['null_Dm']})")
    prd("P1 B2 kink–antikink（週期）：net index = 0",
        r["B2_kink_antikink"]["index"] == 0, f"index={r['B2_kink_antikink']['index']}")
    prd("P1-零模句 B2：ker D₊ = ker D₋ = 1（一對相反 chirality）",
        r["B2_kink_antikink"]["null_Dp"] == 1 and r["B2_kink_antikink"]["null_Dm"] == 1,
        f"ker=({r['B2_kink_antikink']['null_Dp']},{r['B2_kink_antikink']['null_Dm']})")
    prd("P2a B3 winding 1：wind = 1", r["B3_winding1"]["wind"] == "1",
        f"wind={r['B3_winding1']['wind']}")
    prd("P2b B3 winding 1：index = 0（S1）", r["B3_winding1"]["index"] == 0,
        f"index={r['B3_winding1']['index']}")
    prd("P2a′ B3b winding 2：wind = 2", r["B3b_winding2"]["wind"] == "2",
        f"wind={r['B3b_winding2']['wind']}")
    prd("P2b′ B3b winding 2：index = 0", r["B3b_winding2"]["index"] == 0,
        f"index={r['B3b_winding2']['index']}")
    prd("P3a B4 開放鏈單 kink：Q_GW = wind = ½", r["B4_open_kink"]["wind"] == "1/2",
        f"wind={r['B4_open_kink']['wind']}")
    prd("P3b B4 開放鏈單 kink：index = −1", r["B4_open_kink"]["index"] == -1,
        f"index={r['B4_open_kink']['index']}")

    # ---------- 機核事實（chk） ----------
    log("")
    log("== 機核事實 ==")
    chk("F1 五背景之精確 rank 全部算出（rank 0..88 之整數）",
        all(0 <= res[k]["rank_Dp"] <= N and 0 <= res[k]["rank_Dm"] <= N for k in res))
    chk("F2 週期背景（B1/B2/B3/B3b）全部 dim ker D₊ = dim ker D₋（index ≡ 0）",
        all(res[k]["index"] == 0 for k in ("B1_uniform", "B2_kink_antikink",
                                           "B3_winding1", "B3b_winding2")),
        str({k: res[k]["index"] for k in ("B1_uniform", "B2_kink_antikink",
                                           "B3_winding1", "B3b_winding2")}))
    chk("F3 wind 帳：B1=0、B3=1、B3b=2、B4=1/2；B2 係實符號翻轉（±π 病態，約定 +π ⟹ 1）",
        (res["B1_uniform"]["wind"] == "0" and res["B2_kink_antikink"]["wind_ambiguous"]
         and res["B3_winding1"]["wind"] == "1" and res["B3b_winding2"]["wind"] == "2"
         and res["B4_open_kink"]["wind"] == "1/2"))

    # m 掃描（穩定性控制；D3）
    log("")
    log("== m 掃描（|m| = ⅛, ¼, ½, 1）==")
    scan = {}
    for mm in ("1/8", "1/4", "1/2", "1"):
        mv = Fr(mm)
        qm = Qi(mv)
        b1 = [qm] * N
        b2 = [qm if j < 44 else Qi(-mv) for j in range(N)]
        b3 = [plates4[(j // 22) % 4] * qm for j in range(N)]
        b4 = [qm if j < 44 else Qi(-mv) for j in range(N)]
        row = {}
        for tag, masses, per in (("B1", b1, True), ("B2", b2, True),
                                 ("B3", b3, True), ("B4", b4, False)):
            Dp = build_Dp(masses, periodic=per)
            rp = rank_qi(Dp, N)
            rm = rank_qi(adjoint(Dp, N), N)
            row[tag] = dict(null_Dp=N - rp, null_Dm=N - rm, index=(N - rp) - (N - rm))
        scan[mm] = row
        log(f"  m={mm:4s}｜" + "｜".join(
            f"{t}: ker=({row[t]['null_Dp']},{row[t]['null_Dm']}) idx={row[t]['index']}"
            for t in ("B1", "B2", "B3", "B4")))

    chk("F4 m 掃描：B1/B2/B3 之 index 對 m 穩定 = 0",
        all(scan[mm][t]["index"] == 0 for mm in scan for t in ("B1", "B2", "B3")))
    chk("F5 m 掃描：B4 之 index 對 m 穩定 = 0",
        all(scan[mm]["B4"]["index"] == 0 for mm in scan))

    # ---------- 匯總 ----------
    n_pass = sum(1 for _, ok, _ in CHK if ok)
    n_fail = sum(1 for _, ok, _ in CHK if not ok)
    n_hit = sum(1 for _, hit, _ in PRD if hit)
    n_miss = sum(1 for _, hit, _ in PRD if not hit)
    log("")
    log(f"PRED={n_hit} HIT / {n_miss} MISS")
    log(f"PASS={n_pass} FAIL={n_fail}")

    out = {"round": "R1", "script": "01_r01_fermion_zero_modes.py",
           "operator": "D_plus = (S - S^-1) + M  (central difference, Q(i) exact)",
           "N": N, "m_main": "1/2",
           "cases": res, "m_scan": scan,
           "checks": [{"name": t, "ok": ok, "detail": d} for t, ok, d in CHK],
           "predictions": [{"name": t, "hit": h, "detail": d} for t, h, d in PRD],
           "n_pass": n_pass, "n_fail": n_fail, "n_hit": n_hit, "n_miss": n_miss}
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "01_r01_fermion_zero_modes.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    os.makedirs(LOGS, exist_ok=True)
    with open(os.path.join(LOGS, "01_r01_fermion_zero_modes.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
