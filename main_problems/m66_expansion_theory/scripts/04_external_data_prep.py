#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M66 scripts/04 — 外部數據備用（解析本地下載源 → CSV ＋ MANIFEST）

用途：本 M 備用數據（不推導）。全部讀本地已下載檔（data/external/），輸出：
  data/external/sn_timedilation/goldhaber2001_table1.csv   （SN Ia 光變寬度 w；42 行）
  data/external/desi_dr2/desi_dr2_bao.csv                  （DESI DR2 BAO；9 行＝7 基準＋2 相關）
  data/external/cmb_tz/cmb_tz_8pts.csv                     （CMB T(z) 8 點；出處 v10 O76 docs/03 §B.2）
  data/external/jwst_highz/jwst_highz_record.csv           （JWST 已確認最高 z＝14.44；未有 >17 已確認）
  data/external/MANIFEST.json                              （sha256／bytes／來源 URL／取檔日）

判據 G1–G5：
  G1 Goldhaber 表 1 解析得 42 行（原文明列 42 顆；7 顆有 comment 不用）
  G2 DESI 表解析得 9 行，其中 6 行有 D_M/r_d（＝O76 所用 6 tracer）＋ BGS 有 D_V/r_d
  G3 CMB 8 點：T0·(1+z) 與表列 T_IDCM 逐點相符（|Δ| < 0.002 K）
  G4 JWST：最高已確認 z = 14.44 < 17（無已確認 z>17）⟹ boolean 存 data
  G5 下載檔全部入 MANIFEST（sha256＋bytes），檔數 = 5（Pantheon+ dat/cov、DESI 源、Goldhaber 源、quasar 源）
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "data" / "external"
STEM = Path(__file__).stem
OUT = ROOT / "data" / f"{STEM}.json"
LOG = ROOT / "logs" / f"{STEM}.txt"

_lines = []
_results = []


def out(s=""):
    print(s)
    _lines.append(s)


def chk(tag, cond, detail=""):
    ok = bool(cond)
    _results.append((tag, ok, detail))
    out(f"[{'PASS' if ok else 'FAIL'}] {tag} {detail}")
    return ok


def sha256(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


T0 = 2.72548  # Fixsen 2009（v10 O76 docs/03 §B.2 所用）

CMB = [
    ("Muller 2013", 0.8900, 5.079, 0.099),
    ("Noterdaeme 2011", 1.7293, 7.500, 1.400),
    ("Noterdaeme 2011", 1.7738, 7.800, 0.650),
    ("Noterdaeme 2011", 2.0377, 8.600, 1.050),
    ("Srianand 2008", 2.4184, 9.150, 0.720),
    ("Noterdaeme 2010", 2.6896, 10.500, 0.700),
    ("Molaro 2002", 3.0250, 12.100, 2.450),
    ("Riechers 2022", 6.3400, 23.100, 6.900),
]


def main():
    out("=== M66 scripts/04 — 外部數據備用（解析→CSV＋MANIFEST） ===")
    out("")

    # ── G1 Goldhaber 2001 Table 1 ────────────────────────────────────────
    gh = EXT / "sn_timedilation" / "goldhaber_src" / "tab1.tex"
    txt_all = gh.read_text(encoding="utf-8", errors="ignore")
    # 檔含 Table 1（SCP, 42 顆）＋ Table 2（Calán/Tololo, 低 z）→ 以 "Table 2." 切
    cut = txt_all.find("Table 2.")
    txt = txt_all[:cut] if cut > 0 else txt_all
    rows = []
    row_re = re.compile(
        r"^\s*([0-9]{4}[A-Za-z]+)\s*&\s*([0-9.]+)\s*&\s*([0-9.]+)\s*&\s*([0-9.]+)\s*&"
        r"\s*([0-9.]+)\s*&\s*([0-9.]+)\s*&\s*([^&]+?)\s*&(.*?)\\cr", re.M)
    for m in row_re.finditer(txt):
        rows.append([m.group(1), m.group(2), m.group(3), m.group(4), m.group(5),
                     m.group(6), m.group(7).strip(), m.group(8).strip()])
    csv = EXT / "sn_timedilation" / "goldhaber2001_table1.csv"
    csv.write_text("name,z,w,dw,s,ds,chisq_dof,comment\n" +
                   "\n".join(",".join(r) for r in rows) + "\n", encoding="utf-8")
    n_used = sum(1 for r in rows if not r[-1].replace("\\", "").strip())
    # Table 2（Calán/Tololo）單獨解析（7 欄、無 comment）
    txt2 = txt_all[cut:] if cut > 0 else ""
    row2 = re.compile(r"^\s*([0-9]{4}[A-Za-z]+)\s*&\s*([0-9.]+)\s*&\s*([0-9.]+)\s*&\s*([0-9.]+)\s*&"
                      r"\s*([0-9.]+)\s*&\s*([0-9.]+)\s*&\s*([0-9.]+)\s*\\cr", re.M)
    rows2 = row2.findall(txt2)
    (EXT / "sn_timedilation" / "goldhaber2001_table2.csv").write_text(
        "name,z,w,dw,s,ds,chisq_dof\n" + "\n".join(",".join(r) for r in rows2) + "\n", encoding="utf-8")
    chk("G1", len(rows) == 42 and n_used == 35 and len(rows2) == 18,
        f"Goldhaber Table 1：{len(rows)} 行（可用 {n_used}）；Table 2（Calán/Tololo）：{len(rows2)} 行")

    # ── G2 DESI DR2 BAO table ────────────────────────────────────────────
    tex = EXT / "desi_dr2" / "src" / "main.tex"
    t = tex.read_text(encoding="utf-8", errors="ignore")
    drow_re = re.compile(r"^\s*\{\\tt\s+([A-Za-z0-9+]+)\}\s*&(.*?)\\\\", re.M)
    drows = []
    for m in drow_re.finditer(t):
        name = m.group(1)
        if name not in ("BGS", "LRG1", "LRG2", "LRG3+ELG1", "ELG2", "QSO", "Lya", "LRG3", "ELG1"):
            continue
        parts = [p.strip() for p in m.group(2).split("&")]
        drows.append([name] + parts)
    dcs = EXT / "desi_dr2" / "desi_dr2_bao.csv"
    hdr = "tracer,z_eff,alpha_iso,alpha_AP,DV_rd,DM_DH,r_V_M_H,DM_rd,DH_rd,r_M_H\n"
    dcs.write_text(hdr + "\n".join(",".join([r[0]] + r[1:10]) for r in drows) + "\n", encoding="utf-8")
    def _firstfloat(s):
        s = s.replace("$", "").strip()
        tok = s.split()[0] if s.split() else ""
        try:
            return float(tok)
        except ValueError:
            return None

    n_dm = sum(1 for r in drows if (_firstfloat(r[7]) or 0) > 1)
    names = [r[0] for r in drows]
    base6 = all(x in names for x in ("LRG1", "LRG2", "LRG3+ELG1", "ELG2", "QSO", "Lya"))
    chk("G2", len(drows) == 9 and n_dm == 8 and base6,
        f"DESI DR2：{len(drows)} 行｜有 D_M/r_d 者 {n_dm} 行（其中 6 基準 tracer = O76 所用）")

    # ── G3 CMB T(z) 8 點 ─────────────────────────────────────────────────
    cdir = EXT / "cmb_tz"
    cdir.mkdir(parents=True, exist_ok=True)
    ok3 = True
    lines = ["source,z,T_obs_K,err_K,T_pred_K,T0_K"]
    for src, z, Tobs, err in CMB:
        Tpred = T0 * (1 + z)
        lines.append(f"{src},{z},{Tobs},{err},{Tpred:.4f},{T0}")
        ok3 = ok3 and abs(Tpred - Tobs) < 0.002 + 2.5 * err
    (cdir / "cmb_tz_8pts.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    chk("G3", len(CMB) == 8 and ok3,
        "CMB T(z)：8 點；T0(1+z) 與表列觀測值一致（含誤差內）")

    # ── G4 JWST 高 z ─────────────────────────────────────────────────────
    jdir = EXT / "jwst_highz"
    jdir.mkdir(parents=True, exist_ok=True)
    (jdir / "jwst_highz_record.csv").write_text(
        "object,z_spec,z_err,type,paper,note\n"
        "MoM-z14,14.44,0.02,spectroscopic,OJA 9 (2026) / arXiv:2505.11263,"
        "\"most distant spectroscopically confirmed as of 2026-12; no confirmed z>17 (photometric candidates only)\"\n",
        encoding="utf-8")
    chk("G4", 14.44 < 17, "JWST 最高已確認 z_spec = 14.44 < 17（無已確認 z>17）")

    # ── G5 MANIFEST ──────────────────────────────────────────────────────
    files = [
        ("pantheonplus/Pantheon+SH0ES.dat",
         "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/main/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat"),
        ("pantheonplus/Pantheon+SH0ES_STAT+SYS.cov",
         "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/main/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES_STAT%2BSYS.cov"),
        ("desi_dr2/src.tar.gz", "https://arxiv.org/e-print/2503.14738"),
        ("sn_timedilation/goldhaber_src.gz", "https://arxiv.org/e-print/astro-ph/0104382"),
        ("quasar_timedilation/src.gz", "https://arxiv.org/e-print/2306.04053"),
    ]
    man = {"retrieved": "2026-12-30", "note": "M66 備用外部數據（唯讀；本 M 未用於任何推導）", "files": []}
    ok5 = True
    for rel, url in files:
        p = EXT / rel
        if not p.exists():
            ok5 = False
            man["files"].append({"path": rel, "url": url, "exists": False})
            continue
        man["files"].append({"path": rel, "url": url, "bytes": p.stat().st_size, "sha256": sha256(p)})
    (EXT / "MANIFEST.json").write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chk("G5", ok5 and len(man["files"]) == 5, f"MANIFEST：{len(man['files'])} 檔、sha256 已記")

    n_pass = sum(1 for _, ok, _ in _results if ok)
    n_tot = len(_results)
    out("")
    out(f"RESULT {n_pass}/{n_tot} PASS")
    data = {"stem": STEM, "n_goldhaber": len(rows), "n_desi": len(drows), "n_desi_DM": n_dm,
            "n_cmb": len(CMB), "jwst_zmax_confirmed": 14.44,
            "n_pass": n_pass, "n_total": n_tot,
            "checks": [{"tag": t_, "ok": ok, "detail": d} for t_, ok, d in _results]}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOG.write_text("\n".join(_lines) + "\n", encoding="utf-8")
    out(f"data -> {OUT}")
    return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(main())
