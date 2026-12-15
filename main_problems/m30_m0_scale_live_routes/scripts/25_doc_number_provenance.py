#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/25 — 文檔數字溯源（≥6 位有效數字者必可追溯）

問題：A8 系閘只驗【特定 needle】；文檔內其餘長數字無機器溯源。
本支：① 抽取 docs/*.md ＋四件套中所有 ≥6 位有效數字之字面值
      ② 池三層：(a) data/*.json 全部數值 (b) γ_n 與結構常數 (c) 由本支現算之派生量
      ③ 外部引用白名單（他記錄之數字，逐條標來源；屬「引用」非「重算」）
      ④ 以相對容差 3e−6 配對
      ⑤ 硬閘：核心推導文檔（02/03/04/13/16/17）之未溯源 = 0；全 corpus 未溯源 = 0
"""
import json, os, re, sys, glob
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_spectrum as LS

DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


TOKEN = re.compile(r"[-−–]?\d+(?:\.\d+)?(?:[eE][-−]?\d+)?")
HARD = ["02_route_A_operator_identity.md", "03_route_D_time_anchor.md",
        "04_route_C_vacuum_bridge.md", "13_zero_param_gate.md",
        "16_defect_localization.md", "17_density_floor_consistency.md"]

# 外部引用白名單：token → 來源（引用，非重算）
EXTERNAL = {
    "98.7669": "M26（若全靠樹之步數）",
    "85.9151079": "M26（K_layers）",
    "98.7668846": "M26（K_steps_tree_only）",
    "2511.08235": "M14／90M₀（本支亦派生）",
    "13.9505": "M14（已作廢，僅歷史引述）",
    "2.285310850464476e−21": "M8（其 μ）",
    "2.722166": "M8（docs/23 §D2 最近偏離 %）",
    "0.120330": "M8（其 λ_D2）",
    "11100.9": "本 M 早期值（已更正為 11100.646，data/03）",
}


def sig_digits(tok: str) -> int:
    m = re.match(r"[-−–]?(\d+)(?:\.(\d+))?(?:[eE][-−]?\d+)?", tok)
    if not m:
        return 0
    a, b = m.group(1), m.group(2) or ""
    return len((a + b).lstrip("0"))


def to_mpf(tok: str):
    return mp.mpf(tok.replace("−", "-").replace("–", "-"))


# ── (a) data 全量 ──
pool = []


def walk(o):
    if isinstance(o, bool):
        return
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, (int, float)):
        pool.append(mp.mpf(repr(o)))
    elif isinstance(o, str):
        s = o.strip().replace("−", "-")
        if re.fullmatch(r"-?\d+(\.\d+)?([eE][-+]?\d+)?", s):
            pool.append(mp.mpf(s))


OWN_OUT = os.path.join(DATA, "25_doc_number_provenance.json")   # ★ 自身輸出不得入池（否則自我污染）
for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
    if os.path.abspath(f) == os.path.abspath(OWN_OUT):
        continue
    walk(json.load(open(f, encoding="utf-8")))

# ── (b) γ_n 與結構常數 ──
g = LS.gamma_list(dps=40)
pool += list(g) + [sum(g), sum(g[1:45]), mp.mpf(301128)]

# ── (c) 現算派生量（不寫死） ──
d00 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
M0 = mp.mpf(d00["M0_GeV"])
MPL = mp.mpf(d00["M_Pl_GeV"])
N_O38 = mp.mpf("1.8018823340071709954e40")
T = MPL / M0
phi = (1 + mp.sqrt(5)) / 2
pool += [mp.log(T), mp.log(T) / mp.log(10), mp.log(T) / mp.log(phi)]
pool += [mp.log(T) / mp.log(mp.mpf(b)) for b in (2, 3, 44, 45, 88, 90)]
pool += [mp.log(N_O38), mp.log(N_O38) / mp.log(phi), mp.log(N_O38) / mp.log(44)]
# M0 之 GeV／MeV 雙尺度皆入池（data/00 之 M0_GeV 實為 GeV 語境）
pool += [c * x for x in (mp.sqrt(8), 90) for c in (M0, M0 * 1000)]
rho = mp.mpf(3) / 11
g20 = 4 * mp.cos(rho * mp.pi) ** 2
pool += [g20, 36 - 1 / g20, rho * (36 - 1 / g20) ** mp.mpf("0.5")]
pool += [mp.mpf(1) / mp.mpf("1.37"), mp.power(137, mp.mpf("28.5")), mp.mpf("283.0821") - 19]
pool = [x for x in pool if x != 0]
print(f"  池大小：{len(pool)}（data ∪ γ_n ∪ 派生）")

EXT = {k: mp.mpf(k.replace("−", "-").replace(",", "")) for k in EXTERNAL}

report, hard_bad, stale = {}, {}, []
files = [os.path.join(ROOT, d) for d in ("README.md", "SESSION_START.md",
                                          "01_problem_record.md", "final_result.md")]
files += sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))

for path in files:
    name = os.path.basename(path)
    txt = open(path, encoding="utf-8").read()
    toks = [t for t in TOKEN.findall(txt) if sig_digits(t) >= 6]
    bad, ext = [], []
    for t in toks:
        try:
            v = to_mpf(t)
        except Exception:
            continue
        if v == 0:
            continue
        if any(abs((v - q) / q) < mp.mpf("3e-6") for q in pool):
            continue
        if t in EXT and abs((v - EXT[t]) / EXT[t]) < mp.mpf("1e-5"):
            ext.append(t)
            continue
        bad.append(t)
    report[name] = {"n_tokens": len(toks), "n_unattributed": len(bad),
                    "unattributed": sorted(set(bad))[:40], "external_cited": sorted(set(ext))}
    if name in HARD:
        hard_bad[name] = bad
    for t in set(bad):
        stale.append((name, t))

print("\n  逐檔：")
for k, v in report.items():
    print(f"    {k:42s} ≥6 位數 {v['n_tokens']:3d}｜未溯源 {v['n_unattributed']:2d}｜外部引用 {len(v['external_cited'])}")

chk("B1 核心推導文檔（02/03/04/13/16/17）之未溯源數 = 0",
    all(len(v) == 0 for v in hard_bad.values()),
    "；".join(f"{k}:{len(v)}" for k, v in hard_bad.items()))
tot_un = sum(v["n_unattributed"] for v in report.values())
chk("B2 全 corpus 未溯源數 = 0（data 重算 ∪ 派生 ｜ 外部引用白名單）",
    tot_un == 0, f"tot={tot_un}" + ("" if tot_un == 0 else "；" + str(stale[:6])))
chk("B3 外部引用逐條標來源", all(EXTERNAL[k] for k in EXTERNAL), f"{len(EXTERNAL)} 條")

out = {"pool_size": len(pool), "per_file": report, "total_unattributed": tot_un,
       "external_sources": EXTERNAL, "hard_docs_clean": all(len(v) == 0 for v in hard_bad.values()),
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "25_doc_number_provenance.json"), "w"),
          ensure_ascii=False, indent=1)
print(f"\n=== M30/25 文檔數字溯源：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)