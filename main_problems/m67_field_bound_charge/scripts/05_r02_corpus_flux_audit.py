#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M67 R2 — 賬／語料審計：IDCM 語料有無 flux／instanton／規範動能項（Q3b）
＋ Q4 認領判準之機械部分
==========================================================
掃描：v11 main_problems（*.md、*.py；排除本目錄 m67）、
      v10 open_problems_fresh（同樣關鍵詞，只作旁證）
關鍵詞：K1 「規範動能項」｜K2 「instanton／瞬子」｜K3 「磁通／gauge flux／A_μ／A_mu」
"""
import os
import sys
import json

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)               # m67_field_bound_charge
MAIN = os.path.dirname(ROOT)               # main_problems
REPO = os.path.dirname(MAIN)               # v11 repo
V10 = os.path.join(os.path.dirname(REPO), "IDCM-v10.0--It-From-Beat")

DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
LOG, CHK = [], []


def lg(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    lg(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f" — {detail}" if detail else ""))
    return bool(cond)


KEYS = {
    "K1_規範動能項": ["規範動能項"],
    "K2_instanton": ["instanton", "瞬子"],
    "K3_flux規範": ["磁通", "gauge flux", "A_μ", "A_mu", "規範flux"],
}


def scan(root, exclude_substr, exts=(".md", ".py")):
    hits = {k: [] for k in KEYS}
    for dirpath, dirnames, filenames in os.walk(root):
        if exclude_substr and exclude_substr in dirpath:
            continue
        for fn in filenames:
            if not fn.endswith(exts):
                continue
            p = os.path.join(dirpath, fn)
            try:
                lines = open(p, encoding="utf-8", errors="ignore").read().splitlines()
            except OSError:
                continue
            for k, kws in KEYS.items():
                for kw in kws:
                    hitline = next((ln for ln in lines if kw in ln), None)
                    if hitline is not None:
                        hits[k].append((os.path.relpath(p, root), kw,
                                        hitline.strip()[:120]))
                        break
    return hits


def main():
    h11 = scan(MAIN, exclude_substr="m67_field_bound_charge")
    lg("== v11 main_problems 語料掃描（*.md、*.py；排除 m67）==")
    for k in KEYS:
        rows = h11[k]
        files = sorted(set(f for f, _, _ in rows))
        lg(f"  {k}: {len(files)} 檔 / {len(rows)} 處")
        for f, kw, ln in rows[:12]:
            lg(f"      {f}  [{kw}]  {ln}")

    h10 = scan(os.path.join(V10, "open_problems_fresh"), exclude_substr=None) if os.path.isdir(V10) else {k: [] for k in KEYS}
    lg("")
    lg("== v10 open_problems_fresh 旁證 ==")
    for k in KEYS:
        lg(f"  {k}: {len(sorted(set(f for f, _, _ in h10[k])))} 檔")

    # 具體核：「無規範動能項」字樣
    n_nogauge = 0
    for dirpath, _, filenames in os.walk(MAIN):
        if "m67_field_bound_charge" in dirpath:
            continue
        for fn in filenames:
            if not fn.endswith((".md", ".py")):
                continue
            p = os.path.join(dirpath, fn)
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for line in txt.splitlines():
                if "無規範動能項" in line or "无规范动能项" in line:
                    n_nogauge += 1
    lg("")
    lg(f"  「無規範動能項」字樣命中行數 = {n_nogauge}")

    k1files = sorted(set(f for f, _, _ in h11["K1_規範動能項"]))
    k3files = sorted(set(f for f, _, _ in h11["K3_flux規範"]))

    chk("G1 語料有『規範動能項』討論（≥1 檔）且含『無規範動能項』判詞（≥1 行）",
        len(k1files) >= 1 and n_nogauge >= 1,
        f"K1 files={len(k1files)}, n_lines={n_nogauge}")
    chk("G2 K3 flux 關鍵詞命中只屬 m5（引用 v9 Dirac 式 γ^μ(∇_μ+A_μ) 之字樣），"
        "無任何 flux 構型主張",
        all(("m5_" in f) for f in k3files), f"K3 files={k3files}")

    k2files = sorted(set(f for f, _, _ in h11["K2_instanton"]))
    lg("")
    lg("  instanton／瞬子 命中檔：" + ", ".join(k2files))
    in_three = all(any(pref in f for pref in ("m10_", "m56_", "m57_")) for f in k2files)
    chk("G3 instanton 命中只屬 m10（'t Hooft 抑制）／m56（O59 會計）／m57（立題提名）——"
        "無可構造 instanton 場構型",
        in_three, f"files={k2files}")

    # ---- Q4 機械部分 ----
    lg("")
    lg("== Q4 認領判準（P5）之機械部分 ==")
    with open(os.path.join(DATA, "01_r01_fermion_zero_modes.json"), encoding="utf-8") as f:
        d01 = json.load(f)
    with open(os.path.join(DATA, "04_r02_2d_index.json"), encoding="utf-8") as f:
        d04 = json.load(f)
    kw = {k: d01["cases"][k]["wind"] for k in ("B3_winding1", "B3b_winding2")}
    lg(f"  R1 winding：B3 = {kw['B3_winding1']}、B3b = {kw['B3b_winding2']}（皆合法實現）")
    idx_ok = (d01["cases"]["B3_winding1"]["index"] == 0
              and d01["cases"]["B3b_winding2"]["index"] == 0)
    lg(f"  R2 無 flux：index = 0（C1–C4）")
    chk("Q1 k = 1 與 k = 2 皆合法實現（winding 無結構選別；k 自由）",
        idx_ok and kw["B3_winding1"] == "1" and kw["B3b_winding2"] == "2")
    chk("Q2 2D 無 flux 全部 index = 0；naive flux n=1 亦 0（doubling）",
        all(v["index"] == 0 for v in d04["cases"].values()))

    n_pass = sum(1 for _, ok, _ in CHK if ok)
    n_fail = sum(1 for _, ok, _ in CHK if not ok)
    lg("")
    lg(f"PASS={n_pass} FAIL={n_fail}")

    out = {"round": "R2", "script": "05_r02_corpus_flux_audit.py",
           "v11_hits": {k: [[f, kw, ln] for f, kw, ln in h11[k]] for k in KEYS},
           "v10_hits": {k: sorted(set(f for f, _, _ in h10[k])) for k in KEYS},
           "n_nogauge_lines": n_nogauge,
           "checks": [{"name": t, "ok": ok, "detail": d} for t, ok, d in CHK],
           "n_pass": n_pass, "n_fail": n_fail}
    with open(os.path.join(DATA, "05_r02_corpus_flux_audit.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(LOGS, "05_r02_corpus_flux_audit.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
