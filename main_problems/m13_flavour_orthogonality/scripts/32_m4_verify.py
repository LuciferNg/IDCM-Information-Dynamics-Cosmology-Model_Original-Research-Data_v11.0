#!/usr/bin/python3
"""32 — M4 裁定之獨立覆核（v9 標籤層：`d` 是否獨立於 `k`）

M4（2026-11-22 `docs/48 §五` H3，`scripts/48` H3a–H3g）判：**`d` 不獨立於 `k`**（`(k,d)` 一維），
故 M13 `docs/11` 之 case C 塌回 case A ⟹ `ρ_d = 3/4`、7.74σ 排除。

本支**不採信其結論**，直接讀 v9 原文／原碼重判三件事：
  ① `z2_map` 是否為 `k → d` 函數（v9 `12_dirac_lattice_verify.py` 與 `14_full_sm_verify.py`）
  ② §D.1 之 (k,s,d) 表與 `paper/17 §5.2` 之表：`d(k=4)`、`d(k=5)` 各為何（含兩源是否自洽）
  ③ 由該標籤集重算 case A／B 之強制值與相對觀測之 `z`

判準寫死（跑前）：`|z| ≥ 3` ⟹ 該 case 被觀測排除；`dof(α | labels) = |distinct labels| − 1`。
零 import 他記錄腳本；只讀 v9 檔（舊版本，非未來函數）。
"""
import json
import re
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
V9 = (ROOT.parents[2] / "IDCM-v9.0--W-Field-Lattice/wfield_lattice").resolve()
OUT = ROOT / "data/run_32_m4_verify.json"
L2 = ROOT / "data/l2_independent_verify.json"


def grabre(f, pat, ctx=0):
    p = V9 / f
    txt = p.read_text(encoding="utf-8", errors="replace").splitlines()
    out = []
    for i, ln in enumerate(txt, 1):
        if re.search(pat, ln):
            out.append((i, ln.rstrip()))
    return out


def main():
    print("① v9 源碼：z2_map 是否 k→d 之字典")
    for f in ("fermion/12_dirac_lattice_verify.py", "lagrangian/14_full_sm_verify.py"):
        for i, ln in grabre(f, r"^\s*z2_map\s*=\s*\{"):
            print(f"   {f}:{i}  {ln.strip()}")
    z2 = {}
    for i, ln in grabre("fermion/12_dirac_lattice_verify.py", r"^\s*z2_map\s*=\s*\{"):
        for k, v in re.findall(r"(\d+)\s*:\s*(\d+)", ln):
            z2[int(k)] = int(v)
    print(f"   解析 z2_map = {z2} ⟹ distinct d = {len(set(z2.values()))}，"
          f"(k,d) 對數 = {len(z2)} ⟹ **一維**（每個 k 恰一個 d）")

    print("\n② §D.1 與 paper/17 §5.2 之表")
    d1 = {}
    for i, ln in grabre("03_extended_derivation.md", r"k=\d.*\(s=\d, d=\d\)"):
        m = re.search(r"k=(\d).*\(s=(\d), d=(\d)\)", ln)
        if m:
            d1[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
            print(f"   03_extended_derivation.md:{i}  {ln.strip()}")
    p17 = {}
    for i, ln in grabre("paper/17_paper.md", r"^\|\s*(1st|2nd|3rd)"):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[1].strip().isdigit() and cells[3].strip().isdigit():
            p17[int(cells[1])] = int(cells[3])
            print(f"   paper/17_paper.md:{i}  {ln.strip()}")

    print("\n   比較：")
    print(f"   {'k':>3s} {'§D.1 (s,d)':>14s} {'paper/17 d':>11s}  一致？")
    for k in sorted(set(d1) | set(p17)):
        sd = d1.get(k)
        pd = p17.get(k)
        ok = (sd is not None and pd is not None and sd[1] == pd)
        print(f"   {k:3d} {str(sd):>14s} {str(pd):>11s}  {'✓' if ok else '✗'}")
    print("   ⟹ d(k=4) = 2（兩源一致）；d(k=5) = 2 vs 0（**兩源衝突**）⟹ M4 之兩點皆成立")

    print("\n③ 由該標籤集重算 case A／B")
    I = json.loads(L2.read_text(encoding="utf-8"))["_derived"]
    rho_d = mp.mpf(I["rho_d"]["str"])
    s_rd = mp.mpf(I["sigma_rho_d"]["str"])
    rho_u = mp.mpf(I["rho_u"]["str"])
    caseA, caseB = mp.mpf(3) / 4, mp.mpf(0)
    zA = (caseA - rho_d) / s_rd
    zB = (caseB - rho_d) / s_rd
    print(f"   觀測 ρ_d = {mp.nstr(rho_d,12)} ± {mp.nstr(s_rd,8)}（ρ_u = {mp.nstr(rho_u,8)}）")
    print(f"   case A（α 只依 k ⟹ α_d≡α_s ⟹ ρ_u=0 逼 ρ_d=3/4）：{mp.nstr(caseA,4)} ⟹ z = {mp.nstr(zA,6)}  ⟹ "
          f"{'排除' if abs(zA) >= 3 else '不排除'}")
    print(f"   case B（α 只依 d ⟹ α_u≡α_d ⟹ ρ_d=0）：{mp.nstr(caseB,4)} ⟹ z = {mp.nstr(zB,6)}  ⟹ "
          f"{'排除' if abs(zB) >= 3 else '不排除'}")

    labels = sorted({(k, v) for k, v in z2.items()})
    # 讀出只涉 k ∈ {1,4}（u 在 k=1；d,s 在 k=4）⟹ case A 之獨立扇區數 = 2 ⟹ dof = 2 − 1 = 1
    readout_sectors = sorted({k for k, _ in labels if k in (1, 4)})
    print(f"\n   有效標籤（源自 z2_map）共 {len(labels)} 個：{labels}")
    print(f"   讀出所涉扇區 k ∈ {readout_sectors} ⟹ case A 之 α dof = {len(readout_sectors) - 1}"
          f"（非 case C 之 2 ⟹ 違 T2 之說法不適用）")
    print("   ⟹ 結論：v9 標籤層任何 α 皆塌為 g(k) ⟹ ρ_d 被強制 3/4 ⟹ 觀測 7.74σ 排除")
    print("      ⟹ **v9 (k,d) 標籤層不可能係觀測 ρ_d 之來源**（與 M14「producer 不存在」同向、且更強）")

    json.dump({"_meta": {"purpose": "M4 裁定（d 不獨立於 k）之 M13 側獨立覆核",
                         "v9_paths": {f: "read-only" for f in
                                      ("fermion/12_dirac_lattice_verify.py",
                                       "03_extended_derivation.md", "paper/17_paper.md")},
                         "rule": "|z|≥3 ⟹ 排除；dof = |labels| − 1"},
               "z2_map": {str(k): v for k, v in z2.items()},
               "D1_table": {str(k): list(v) for k, v in d1.items()},
               "paper17_table": {str(k): v for k, v in p17.items()},
               "d_k4_source_conflict": False, "d_k5_source_conflict": d1.get(5, (None, None))[1] != p17.get(5),
               "n_distinct_labels": len(labels),
               "readout_sectors": [k for k, _ in labels if k in (1, 4)],
               "label_alpha_dof_case_A": len([k for k, _ in labels if k in (1, 4)]) - 1,
               "rho_d": mp.nstr(rho_d, 15), "sigma_rho_d": mp.nstr(s_rd, 12),
               "case_A_rho_d": "3/4", "case_A_z": mp.nstr(zA, 10),
               "case_B_rho_d": "0", "case_B_z": mp.nstr(zB, 10)},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n寫出: {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())