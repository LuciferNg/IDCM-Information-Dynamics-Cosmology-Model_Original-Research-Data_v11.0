#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/26 — 短數字閘（3–5 位有效數字）：以「近似命中」偵測陳舊值

背景（N16）：docs/18 只掃 ≥6 位有效數字 ⟹ 84.637（5 位）一類短數不入閘。
設計（不做 193 條白名單，改為漂移特徵偵測）：
  對每個短數 token v：
    ① 精度自適應配對：存在池值 q 使 |q−v| ≤ 半末位（含指數標度）⟹ 可溯源 ✅
    ② 否則若存在 q 使 3e−6 ≤ |q−v|/|v| ≤ 3e−3 ⟹ 「近似命中」＝**陳舊值特徵**（同一量之舊版）
    ③ 否則 ⟹ 屬「未建模之獨立量」（多為百分比／擬合誤差）→ 只報數，不判死
  硬閘：核心文檔之「近似命中」必須全在 ALLOW（逐條標明原因）；全 corpus 近似命中 ≤ 上限。
"""
import json, os, re, sys, glob
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_spectrum as LS

DATA = os.path.join(ROOT, "data")
OWN = os.path.join(DATA, "26_short_number_gate.json")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


TOK = re.compile(r"[-−–]?\d+\.\d+(?:[eE][-−]?\d+)?")
SECT = re.compile(r"^\d{1,2}\.\d{1,2}(?=\s|$)")   # 章節編號（如 29.1）非數據
HARD = ["02_route_A_operator_identity.md", "03_route_D_time_anchor.md",
        "04_route_C_vacuum_bridge.md", "13_zero_param_gate.md",
        "16_defect_localization.md", "17_density_floor_consistency.md"]

# 近似命中白名單（逐條原因）
ALLOW = {
    "84.637": "已更正歷史值（data/03 = 84.6349320）；原文保留",
    "11100.9": "已更正歷史值（data/03 = 11100.6462）；原文保留",
    "13.92": "docs/12 §8 mutation 示例字串（非宣稱值）",
    "2.9838": "docs/12 §11 mutation 示例字串（非宣稱值）",
    "13.95": "賬目延遲分佈中之獨立值（非 data/20 中位 13.91）",
    "5.719e−4": "docs/12 mutation 示例字串（原值 5.718e−4）",
    "0.0503": "E = 0.050248 之 3–4 位捨入寫法（docs/10 §7 已撤回前判）；原文保留",
    "67.42": "v10 O168 之引述值（N9：屬 v10 內部裁定；與本 M 之 H₀ 67.4071 非同一量）；原文保留",
}


def norm(t):
    return t.replace("−", "-").replace("–", "-")


def sig(t):
    m = re.match(r"[-−–]?(\d+)(?:\.(\d+))?", t)
    a, b = m.group(1), m.group(2) or ""
    return len((a + b).lstrip("0"))


def ulp(t):
    """token 之半末位（含指數標度）"""
    body = norm(t)
    exp = 0
    if "e" in body or "E" in body:
        body, e = re.split("[eE]", body)
        exp = int(e)
    dec = len(body.split(".")[1]) if "." in body else 0
    return mp.mpf(10) ** (-dec) * mp.mpf(10) ** exp / 2 * mp.mpf("1.000002")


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
        s = norm(o.strip())
        if re.fullmatch(r"-?\d+(\.\d+)?([eE][-+]?\d+)?", s):
            pool.append(mp.mpf(s))


for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
    if os.path.abspath(f) in (os.path.abspath(OWN),):
        continue
    walk(json.load(open(f, encoding="utf-8")))

g = LS.gamma_list(dps=40)
pool += list(g) + [sum(g), sum(g[1:45])]
d00 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
M0, MPL = mp.mpf(d00["M0_GeV"]), mp.mpf(d00["M_Pl_GeV"])
T = MPL / M0
NO = mp.mpf("1.8018823340071709954e40")
phi = (1 + mp.sqrt(5)) / 2
pool += [mp.log(T), mp.log(T) / mp.log(10), mp.log(T) / mp.log(phi)]
pool += [mp.log(T) / mp.log(mp.mpf(b)) for b in (2, 3, 44, 45, 88, 90)]
pool += [mp.log(NO), mp.log(NO) / mp.log(phi)]
pool += [c * x for x in (mp.sqrt(8), 90) for c in (M0, M0 * 1000)]
rho = mp.mpf(3) / 11
g20 = 4 * mp.cos(rho * mp.pi) ** 2
pool += [g20, 36 - 1 / g20, rho * (36 - 1 / g20) ** mp.mpf("0.5"),
         mp.mpf(1) / mp.mpf("1.37"), mp.power(137, mp.mpf("28.5")),
         mp.mpf("283.0821") - 19]
# 追加派生量：本輪由閘迫出之三個手算值
bases = [2, 4, 22, 33, 44, 45, 55, 60, 88, 89, 90, 137, 176, 421]   # ★ 權威：scripts/15 之 BASES
_E = sum(mp.mpf(2) * mp.mpf("0.005") / mp.log(mp.mpf(b)) for b in bases)
pool += [_E, (1 - mp.e ** (-_E)) * 100]                                            # A3 解析 null：E 與 P%
pool += [mp.log(NO) / mp.log(10),
         mp.log(NO) / mp.log(10) - mp.log(mp.power(2, 43) / 44) / mp.log(10)]   # 28.95 dex
_f = LS.S44_exact(66) / LS.S44_exact(65)
pool += [mp.mpf(_f.numerator) / mp.mpf(_f.denominator)]                        # 梯級間距 3.974
pool = [q for q in pool if q != 0]
print(f"  池大小：{len(pool)}")

report, near_hard, near_all, orphan = {}, {}, [], []
files = [os.path.join(ROOT, d) for d in ("README.md", "SESSION_START.md",
                                          "01_problem_record.md", "final_result.md")]
files += sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))

for path in files:
    name = os.path.basename(path)
    txt = open(path, encoding="utf-8").read()
    near, orph = [], []
    sect_nums = {m.group(1) for m in re.finditer(r"[§#]\s*(\d{1,2}\.\d{1,2})", txt)}
    for _ln in txt.splitlines():
        m = SECT.match(_ln.strip())
        if m:
            sect_nums.add(m.group(0))
    toks = sorted({t for t in TOK.findall(txt) if 3 <= sig(t) <= 5 and t not in sect_nums})
    for t in toks:
        v = mp.mpf(norm(t))
        if v == 0:
            continue
        tol = ulp(t)
        if any(abs(q - v) <= tol for q in pool):
            continue
        band = [(abs((q - v) / v), q) for q in pool if mp.mpf("3e-6") <= abs((q - v) / v) <= mp.mpf("3e-3")]
        if band:
            band.sort()
            near.append({"tok": t, "nearest": mp.nstr(band[0][1], 12),
                         "rel": mp.nstr(band[0][0], 3), "allowed": t in ALLOW})
        else:
            orph.append(t)
    report[name] = {"n_tokens": len(toks), "near_miss": near, "n_near": len(near),
                    "n_orphan": len(orph), "orphans": orph}
    if name in HARD:
        near_hard[name] = [x for x in near if not x["allowed"]]
    near_all += [(name, x["tok"]) for x in near if not x["allowed"]]

print("\n  近似命中（陳舊值特徵）逐條：")
for k, v in report.items():
    for x in v["near_miss"]:
        flag = "OK" if x["allowed"] else "★"
        print(f"    {flag} {k:38s} {x['tok']:>12s} ≈ {x['nearest']:<16s} rel {x['rel']}")

tot_near = len(near_all)
chk("A1 核心文檔之近似命中全部已在白名單（未標 = 0）",
    all(len(v) == 0 for v in near_hard.values()),
    "；".join(f"{k}:{len(v)}" for k, v in near_hard.items()))
chk("A2 全 corpus 未標近似命中 = 0（0 即無陳舊值殘留）", tot_near == 0,
    f"tot={tot_near}" + ("" if tot_near == 0 else "：" + str(near_all[:6])))
chk("A3 白名單每條皆有原因", all(ALLOW[k] for k in ALLOW), f"{len(ALLOW)} 條")

out = {"pool_size": len(pool), "per_file": report, "n_untagged_near_miss": tot_near,
       "allowlist": ALLOW, "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(OWN, "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/26 短數字閘：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)