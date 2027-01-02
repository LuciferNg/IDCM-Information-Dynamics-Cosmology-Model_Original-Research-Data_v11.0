#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M67 R2 — 主判據：2D 晶格 Weyl 算子之 index（無 flux ⟹ 0；naive flux ⟹ doubling）
=================================================================================
預註冊：docs/03_r02_prereg.md
  (D₊ψ)(x,y) = [Uₓ(x,y)ψ(x+1,y) − Uₓ*(x−1,y)ψ(x−1,y)]
              + i[U_y(x,y)ψ(x,y+1) − U_y*(x,y−1)ψ(x,y−1)] + m(x,y)ψ
  D₋ = D₊† ；index = dim ker D₊ − dim ker D₋（ℚ(i) 精確）
背景：C1 均勻 m=½｜C2 階梯｜C3 相位 winding m=½·i^x｜C4 m=0
flux：Uₓ(L−1,y) = e^{2πi n y/Ly}（Ly=4 ⟹ i^{n y} ∈ ℚ(i)），n=1 ⟹ 一 flux 量子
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
Qi, rank_qi, adjoint = _m.Qi, _m.rank_qi, _m.adjoint

DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
LOG, CHK, PRD = [], [], []


def lg(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    lg(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(cond)


def prd(tag, hit, detail=""):
    PRD.append((tag, bool(hit), detail))
    lg(f"[{'HIT' if hit else 'MISS'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(hit)


def build2d(Lx, Ly, mfun, nflux=0):
    N = Lx * Ly
    I = Qi(0, 1)

    def ux(x, y):
        if nflux and x % Lx == Lx - 1:
            # e^{2πi n y/Ly}；Ly=4 ⟹ i^{n y}
            if Ly == 4:
                q = (nflux * y) % 4
                return [Qi(1), Qi(0, 1), Qi(-1), Qi(0, -1)][q]
            raise ValueError("Ly must be 4 for exact flux")
        return Qi(1)

    def uy(x, y):
        return Qi(1)

    D = [[Qi(0) for _ in range(N)] for _ in range(N)]
    idx = lambda x, y: (x % Lx) * Ly + (y % Ly)
    for x in range(Lx):
        for y in range(Ly):
            i = idx(x, y)
            D[i][idx(x + 1, y)] = D[i][idx(x + 1, y)] + ux(x, y)
            D[i][idx(x - 1, y)] = D[i][idx(x - 1, y)] + (-ux(x - 1, y).conj())
            D[i][idx(x, y + 1)] = D[i][idx(x, y + 1)] + (I * uy(x, y))
            D[i][idx(x, y - 1)] = D[i][idx(x, y - 1)] + (-I * uy(x, y - 1).conj())
            D[i][i] = D[i][i] + mfun(x, y)
    return D


def index_of(Lx, Ly, mfun, nflux=0):
    D = build2d(Lx, Ly, mfun, nflux=nflux)
    N = Lx * Ly
    rp = rank_qi(D, N)
    rm = rank_qi(adjoint(D, N), N)
    return dict(rank_Dp=int(rp), rank_Dm=int(rm),
                null_Dp=int(N - rp), null_Dm=int(N - rm),
                index=int((N - rp) - (N - rm)))


def main():
    half = Qi(Fr(1, 2))
    zero = Qi(0)

    backgrounds = {
        "C1_uniform": lambda x, y: half,
        "C2_step": lambda x, y: half if x < 2 else Qi(-Fr(1, 2)),
        "C3_phase_winding": lambda x, y: Qi(0, Fr(1, 2)) if x % 4 == 1 else (
            Qi(-Fr(1, 2)) if x % 4 == 2 else (
                Qi(0, -Fr(1, 2)) if x % 4 == 3 else half)),
        "C4_massless": lambda x, y: zero,
    }

    res = {}
    lg("== 無 flux（Lx=Ly=4）==")
    for name, f in backgrounds.items():
        r = index_of(4, 4, f, nflux=0)
        res[name] = r
        lg(f"  {name:18s}｜ker=({r['null_Dp']},{r['null_Dm']})｜index={r['index']}")

    lg("")
    lg("== 無 flux（Lx=Ly=6；只 C1、C4）==")
    for name, f in (("C1_uniform", backgrounds["C1_uniform"]),
                    ("C4_massless", backgrounds["C4_massless"])):
        r = index_of(6, 6, f, nflux=0)
        res[name + "_L6"] = r
        lg(f"  {name}_L6｜ker=({r['null_Dp']},{r['null_Dm']})｜index={r['index']}")

    lg("")
    lg("== flux（n=1；Lx=Ly=4；seam Uₓ(3,y) = i^y）==")
    rf = index_of(4, 4, backgrounds["C1_uniform"], nflux=1)
    res["F_flux1"] = rf
    lg(f"  flux n=1（m=½）｜ker=({rf['null_Dp']},{rf['null_Dm']})｜index={rf['index']}")
    rf0 = index_of(4, 4, backgrounds["C4_massless"], nflux=1)
    res["F_flux1_massless"] = rf0
    lg(f"  flux n=1（m=0）｜ker=({rf0['null_Dp']},{rf0['null_Dm']})｜index={rf0['index']}")

    # ---------- 預測 ----------
    lg("")
    lg("== 預測（docs/03 §二）==")
    prd("P4 2D 無 flux ⟹ index = 0（C1–C4 ＋ L6）",
        all(res[k]["index"] == 0 for k in res if not k.startswith("F_")))
    prd("P4b naive 晶格 flux n=1 ⟹ index = 0（doubling 抵消 AC index）",
        rf["index"] == 0 and rf0["index"] == 0,
        f"index(m=½)={rf['index']}, index(m=0)={rf0['index']}")

    # ---------- 機核事實 ----------
    lg("")
    lg("== 機核事實 ==")
    chk("F1 無 flux C4 m=0：ker D₊ = ker D₋ = 4（L=4 自由 2D 之 4 doublers）",
        res["C4_massless"]["null_Dp"] == 4 and res["C4_massless"]["null_Dm"] == 4,
        f"({res['C4_massless']['null_Dp']},{res['C4_massless']['null_Dm']})")
    chk("F2 無 flux 全部背景 index = 0",
        all(v["index"] == 0 for k, v in res.items() if not k.startswith("F_")))
    chk("F3 flux n=1 之 index = 0（同 naive doubling 相容）",
        rf["index"] == 0 and rf0["index"] == 0)

    n_pass = sum(1 for _, ok, _ in CHK if ok)
    n_fail = sum(1 for _, ok, _ in CHK if not ok)
    n_hit = sum(1 for _, h, _ in PRD if h)
    n_miss = sum(1 for _, h, _ in PRD if not h)
    lg("")
    lg(f"PRED={n_hit} HIT / {n_miss} MISS")
    lg(f"PASS={n_pass} FAIL={n_fail}")

    out = {"round": "R2", "script": "04_r02_2d_index.py", "cases": res,
           "checks": [{"name": t, "ok": ok, "detail": d} for t, ok, d in CHK],
           "predictions": [{"name": t, "hit": h, "detail": d} for t, h, d in PRD],
           "n_pass": n_pass, "n_fail": n_fail, "n_hit": n_hit, "n_miss": n_miss}
    with open(os.path.join(DATA, "04_r02_2d_index.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(LOGS, "04_r02_2d_index.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
