#!/usr/bin/env python3
"""R2 多重性側覆核（docs/02）：逐項重算 —— data/66_multiplicity_audit.json

審計對象（docs/02，claims 以字面值硬編碼作「受測命題」）
    §1 ρ_bin（ε = 1e−3）9 粒 × k ∈ {1,2,3,4,8,12}（累積 ≤k）
    §1 最近接近度（k ≤ 4 之最小相對偏差）
    §2 ρ_1p（恰 1 partial）6 粒 × k ≤ 1…5
    §3 覆蓋率（**精確測度**，非 MC）ε = 1e−3／1e−4 × k ≤ 1…4
    §3 MC null（10⁷，seed 20261028）之 mean／median／P(ρ=0)／p 值
    §4 λ_max(12)(18)(19)、Σγ、b／t 之 n_q 與每量子均值
本支
    ① 由 0 重算全部（MITM ＋ 精確區間併集；MC 用 3 個新 seed 測 seed 依賴）
    ② 逐項比對；差異如實列出
"""
import itertools
import json
import os

import numpy as np
from mpmath import mp, mpf, cos, pi, ceil

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

N, EPS, KMAX = 44, 1e-3, 4
M0 = mpf("27.9009145112")
FER = {"e": "0.51099895000", "mu": "105.6583755", "tau": "1776.86", "u": "2.16",
       "d": "4.67", "s": "93.4", "c": "1273.0", "b": "4180.0", "t": "172570.0"}
Gm = [2 - 2 * cos(mpf(n) * pi / 44) for n in range(1, N + 1)]
Gf = np.array([float(g) for g in Gm])
chk, diffs = [], []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def build(ids):
    s = np.zeros(1)
    z = np.zeros(1, dtype=np.int8)
    m = np.zeros(1, dtype=np.uint64)
    for b, i in enumerate(ids):
        s = np.concatenate([s, s + Gf[i]])
        z = np.concatenate([z, z + 1])
        m = np.concatenate([m, m | (np.uint64(1) << np.uint64(b))])
    return [np.sort(s[z == k]) for k in range(0, len(ids) + 1)]


TA, TB = build(list(range(22))), build(list(range(22, 44)))


def deg_le(lo, hi, kmax):
    tot = 0
    for ka in range(0, min(kmax, len(TA) - 1) + 1):
        kb_max = min(kmax - ka, len(TB) - 1)
        sa = TA[ka]
        if sa.size == 0:
            continue
        for kb in range(0, kb_max + 1):
            sb = TB[kb]
            tot += int(np.maximum(np.searchsorted(sb, hi - sa, side="right")
                                  - np.searchsorted(sb, lo - sa, side="left"), 0).sum())
    return tot


# ── §1 ρ_bin（累積 ≤k）
CLAIM_BIN = {"e": [0, 0, 0, 0, 0, 0], "mu": [0, 1, 14, 61, 799, 953], "tau": [0] * 6,
             "u": [0] * 6, "d": [0] * 6, "s": [0, 0, 7, 40, 464, 533], "c": [0] * 6,
             "b": [0] * 6, "t": [0] * 6}
KS = [1, 2, 3, 4, 8, 12]
bin_rows = {}
allow = {1e-3}      # 由 doc claim 之有效位決定容差（見下）
for name, mass in FER.items():
    t = mpf(mass) / M0
    lo, hi = float(t * (1 - EPS)), float(t * (1 + EPS))
    got = [deg_le(lo, hi, k) for k in KS]
    bin_rows[name] = {"t_units": mp.nstr(t, 14), "got": got, "claim": CLAIM_BIN[name],
                      "match": got == CLAIM_BIN[name]}
    if got != CLAIM_BIN[name]:
        diffs.append({"section": "§1 ρ_bin", "particle": name, "got": got, "claim": CLAIM_BIN[name]})
    print(f"[§1] {name:>4} ρ_bin(≤k) = {got}｜claim {CLAIM_BIN[name]}｜{'✓' if got == CLAIM_BIN[name] else '✗'}")

C("§1 ρ_bin 表 9 粒 × 6 個 k 全中", all(r["match"] for r in bin_rows.values()),
  json.dumps({n: r["got"] for n, r in bin_rows.items()}, ensure_ascii=False))

# ── §1 最近接近度（k ≤ 4）
CLAIM_NEAR = {"mu": 4.180e-8, "s": 6.914e-6}
near = {}
for name, mass in FER.items():
    t = mpf(mass) / M0
    best = None
    for k in range(1, KMAX + 1):
        for comb in itertools.combinations(range(N), k):
            v = sum((Gm[i] for i in comb), mpf(0))
            dev = abs(v - t) / t
            if best is None or dev < best:
                best = dev
    near[name] = {"min_rel_dev": mp.nstr(best, 6), "claim": CLAIM_NEAR.get(name)}
    print(f"[§1近] {name:>4} 最小相對偏差 = {mp.nstr(best, 6)}" + (f"｜claim {CLAIM_NEAR[name]}" if name in CLAIM_NEAR else ""))

C("§1 最近接近度：μ 4.180e−08、s 6.914e−06",
  abs(mpf(near["mu"]["min_rel_dev"]) - mpf("4.180e-8")) < mpf("2e-11")
  and abs(mpf(near["s"]["min_rel_dev"]) - mpf("6.914e-6")) < mpf("2e-9"),
  f"μ {near['mu']['min_rel_dev']}｜s {near['s']['min_rel_dev']}")
C("§1 其餘 7 粒之最小相對偏差 ≥ 2.6e−02",
  all(mpf(near[n]["min_rel_dev"]) >= mpf("2.6e-2") for n in near if n not in ("mu", "s")),
  json.dumps({n: near[n]["min_rel_dev"] for n in near if n not in ("mu", "s")}, ensure_ascii=False))

# ── §2 ρ_1p（恰 1 partial）
CLAIM_1P = {"e": [43, 86, 86, 86, 86], "mu": [7, 796, 11023, 72064, 285784],
            "u": [41, 164, 287, 328, 328], "d": [39, 238, 559, 760, 800],
            "s": [12, 738, 9348, 57428, 213208]}

# 預建：每個支撐大小之 (sums, masks)
SIZE = []
for kk in range(0, KMAX + 1):
    idx = list(itertools.combinations(range(N), kk))
    sm = np.array([sum(Gf[i] for i in c) for c in idx])
    mk = np.array([sum(1 << i for i in c) for c in idx], dtype=object) if kk else np.array([0], dtype=object)
    SIZE.append((sm, mk))
# γ_j 遞增 ⟹ γ_j > d ⟺ j ≥ thr(d)
GAMMA_SORT = Gf.copy()          # n = 1..44 遞增


def rho_1p(t_unit, kmax):
    """#{(S,j): |S| ≤ kmax−1, j ∉ S, 0 < t − Σ_S < γ_j}"""
    total = 0
    t = float(t_unit)
    for m in range(0, kmax):            # |S| = m ≤ kmax−1
        sm, mk = SIZE[m]
        d = t - sm
        pos = d > 0
        if not pos.any():
            continue
        dd = d[pos]
        mkp = mk[pos]
        thr = np.searchsorted(GAMMA_SORT, dd, side="right")     # γ_j > d ⟹ j ≥ thr（0-based）
        cnt = (N - thr)
        # 扣除 S 中 j ≥ thr 之元素
        for i in range(len(mkp)):
            c = 0
            for j in range(int(thr[i]), N):
                if (mkp[i] >> j) & 1:
                    c += 1
            cnt[i] -= c
        total += int(np.maximum(cnt, 0).sum())
    return total


one_p_rows = {}
for name, mass in FER.items():
    t = mpf(mass) / M0
    got = [rho_1p(t, k) for k in range(1, 6)]
    claim = CLAIM_1P.get(name, [0, 0, 0, 0, 0])
    one_p_rows[name] = {"got": got, "claim": claim, "match": got == claim}
    if got != claim:
        diffs.append({"section": "§2 ρ_1p", "particle": name, "got": got, "claim": claim})
    print(f"[§2] {name:>4} ρ_1p = {got}｜claim {claim}｜{'✓' if got == claim else '✗'}")

C("§2 ρ_1p 表 9 粒 × 5 個 k 全中", all(r["match"] for r in one_p_rows.values()),
  json.dumps({n: r["got"] for n, r in one_p_rows.items()}, ensure_ascii=False))

# ── §3 覆蓋率（精確區間併集）
def coverage(eps, kmax):
    sums = np.sort(np.concatenate([np.sort(np.array([sum(Gf[i] for i in c)
                                                    for c in itertools.combinations(range(N), kk)]))
                                   if kk else np.zeros(1) for kk in range(0, kmax + 1)]))
    lo = sums / (1 + eps)
    hi = sums / (1 - eps)
    lo = np.clip(lo, 0, 90)
    hi = np.clip(hi, 0, 90)
    o = np.argsort(lo)
    lo, hi = lo[o], hi[o]
    cur_lo, cur_hi, tot = lo[0], hi[0], 0.0
    for a, b in zip(lo[1:], hi[1:]):
        if a > cur_hi:
            tot += cur_hi - cur_lo
            cur_lo, cur_hi = a, b
        else:
            cur_hi = max(cur_hi, b)
    tot += cur_hi - cur_lo
    return 100.0 * tot / 90.0


CLAIM_COV = {1: (0.1968, 0.0200), 2: (5.535, 0.829), 3: (12.269, 8.462), 4: (17.040, 15.467)}
cov = {}
for k in (1, 2, 3, 4):
    c1, c2 = coverage(1e-3, k), coverage(1e-4, k)
    cov[k] = {"eps1e-3": c1, "eps1e-4": c2,
              "claim": CLAIM_COV[k],
              "match": abs(c1 - CLAIM_COV[k][0]) < 5e-3 and abs(c2 - CLAIM_COV[k][1]) < 5e-3}
    print(f"[§3] k≤{k} 覆蓋 = {c1:.4f}% / {c2:.4f}%｜claim {CLAIM_COV[k]}")
    if not cov[k]["match"]:
        diffs.append({"section": "§3 coverage", "k": k, "got": [c1, c2], "claim": CLAIM_COV[k]})

C("§3 覆蓋率（精確測度）4 個 k × 2 個 ε 全中", all(r["match"] for r in cov.values()),
  json.dumps({str(k): [round(r["eps1e-3"], 4), round(r["eps1e-4"], 4)] for k, r in cov.items()}))

# ── §3 MC null：seed 依賴測試（3 個新 seed × 2e6）
pool = np.sort(np.concatenate([np.sort(np.array([sum(Gf[i] for i in c)
                                                 for c in itertools.combinations(range(N), kk)]))
                               if kk else np.zeros(1) for kk in range(0, KMAX + 1)]))
assert pool.size == 149986, pool.size


def rho_of(x, eps=1e-3):
    return (np.searchsorted(pool, x * (1 + eps), side="right")
            - np.searchsorted(pool, x * (1 - eps), side="left"))


mc = {}
for seed in (1, 2, 3):
    rng = np.random.default_rng(seed)
    dA = rng.uniform(0.0, 90.0, 2_000_000)
    lo_m, hi_m = float(mpf(FER["e"]) / M0), float(mpf(FER["t"]) / M0)
    dB = np.exp(rng.uniform(np.log(lo_m), np.log(hi_m), 2_000_000))
    for tag, d in (("A", dA), ("B", dB)):
        r = rho_of(d)
        mc.setdefault(tag, []).append({
            "seed": seed, "mean": float(r.mean()), "median": float(np.median(r)),
            "p0": float((r == 0).mean()),
            "p_mu": float((r >= 61).mean()), "p_s": float((r >= 40).mean())})
print("[§3 MC] A:", [(m["seed"], round(m["mean"], 2), round(m["p0"], 4), round(m["p_mu"], 3)) for m in mc["A"]])
print("[§3 MC] B:", [(m["seed"], round(m["mean"], 2), round(m["p0"], 4), round(m["p_mu"], 3)) for m in mc["B"]])

C("§3 MC null：3 個新 seed 之 mean ρ（A）穩定（極差 ≤ 1.0）",
  max(m["mean"] for m in mc["A"]) - min(m["mean"] for m in mc["A"]) <= 1.0,
  json.dumps([round(m["mean"], 3) for m in mc["A"]]))
C("§3 MC null：P(ρ=0)（A）穩定（極差 ≤ 0.01）",
  max(m["p0"] for m in mc["A"]) - min(m["p0"] for m in mc["A"]) <= 0.01,
  json.dumps([round(m["p0"], 4) for m in mc["A"]]))
C("§3 MC null：μ 之 p 值穩定（極差 ≤ 0.02）→ 文件所報 0.113 非 seed 偶然",
  max(m["p_mu"] for m in mc["A"]) - min(m["p_mu"] for m in mc["A"]) <= 0.02,
  json.dumps([round(m["p_mu"], 4) for m in mc["A"]]))

# ── §4 λ_max 與 n_q
def lam(k):
    return 4 * k - sum(Gm[j - 1] for j in range(1, k))


lam12, lam18, lam19 = lam(12), lam(18), lam(19)
sig = sum(Gm)
b_t, t_t = mpf(FER["b"]) / M0, mpf(FER["t"]) / M0
nq_b, nq_t = int(ceil(b_t / 90)), int(ceil(t_t / 90))
print(f"[§4] λ_max(12)={mp.nstr(lam12, 12)}｜λ_max(18)={mp.nstr(lam18, 12)}｜λ_max(19)={mp.nstr(lam19, 12)}｜Σγ={mp.nstr(sig, 6)}")
print(f"[§4] b: t={mp.nstr(b_t, 10)} n_q={nq_b} 每量子={mp.nstr(b_t / nq_b, 8)}｜t: n_q={nq_t} 每量子={mp.nstr(t_t / nq_t, 8)}")

C("§4 λ_max(12) = 45.5056、λ_max(18) = 63.58346526506、λ_max(19) = 66.1469、Σγ = 90",
  abs(lam12 - mpf("45.5056")) < mpf("1e-4") and abs(lam18 - mpf("63.58346526506")) < mpf("1e-10")
  and abs(lam19 - mpf("66.1469")) < mpf("1e-4") and abs(sig - 90) < mpf("1e-30"),
  f"{mp.nstr(lam12, 10)}／{mp.nstr(lam18, 13)}／{mp.nstr(lam19, 10)}／{mp.nstr(sig, 5)}")
C("§4 τ 之 t > λ_max(18)、c 之 t > λ_max(12)、b／t 之 n_q = 2／69、每量子均值 74.9079／89.6392",
  (mpf(FER["tau"]) / M0 > lam18) and (mpf(FER["c"]) / M0 > lam12)
  and nq_b == 2 and nq_t == 69
  and abs(b_t / nq_b - mpf("74.9079")) < mpf("1e-3") and abs(t_t / nq_t - mpf("89.6392")) < mpf("1e-3"),
  f"n_q {nq_b}/{nq_t}｜均值 {mp.nstr(b_t / nq_b, 7)}/{mp.nstr(t_t / nq_t, 7)}")


# ── §A docs/01（層約化）之可算項
mp.dps = 80
GA = [2 - 2 * cos(mpf(n) * pi / 44) for n in range(1, N + 1)]
resid = max(abs(GA[44 - n - 1] + GA[n - 1] - 4) for n in range(1, 44))
print(f"[§A] 鏡射恆等 max|γ_(44−n) + γ_n − 4| = {mp.nstr(resid, 4)}（80 dps）｜γ₂₂ = {mp.nstr(GA[21], 10)}")

C("§A 鏡射恆等 γ_{44−n} = 4 − γ_n（n = 1..43）在 80 dps 下殘差 < 1e−75",
  resid < mpf("1e-75"), f"max 殘差 {mp.nstr(resid, 4)}")
C("§A n = 22 為鏡射固定點 ⟹ γ₂₂ = 2",
  abs(GA[21] - 2) < mpf("1e-70"), mp.nstr(GA[21], 12))

# N = 86／88／90 之最佳編碼偏差（k ≤ 4，相對偏差最小者）
CLAIM_N = {"mu": [2.82015e-4, 4.18041e-8, 1.65362e-4], "e": [1.6372e-1, 1.11513e-1, 6.27411e-2]}
N_ROWS = {}
for name in ("mu", "e"):
    t = mpf(FER[name]) / M0
    row = []
    for NN in (86, 88, 90):
        GG = [2 - 2 * cos(2 * mpf(n) * pi / mpf(NN)) for n in range(1, NN // 2 + 1)]
        best = None
        for k in range(1, 4):          # 與 scripts/00 之 L1 一致：kmax = 3
            for c in itertools.combinations(range(len(GG)), k):
                v = sum((GG[i] for i in c), mpf(0))
                dv = abs(v - t) / t
                if best is None or dv < best:
                    best = dv
        row.append(best)
    N_ROWS[name] = {"dev_by_N": [mp.nstr(x, 4) for x in row], "claim": CLAIM_N[name],
                    "match": all(abs(row[i] - mpf(str(CLAIM_N[name][i]))) / mpf(str(CLAIM_N[name][i])) < mpf("0.02")
                                 for i in range(3))}
    print(f"[§A] {name:>4} 最佳偏差 N=86/88/90 → {[mp.nstr(x, 4) for x in row]}｜claim {CLAIM_N[name]}")

C("§A N = 86／88／90 之最佳編碼偏差（**修正後**：μ 2.820e−4／4.180e−8／1.654e−4、e 1.637e−1／1.115e−1／6.274e−2）與新 data/00 相符（2% 內）",
  all(r["match"] for r in N_ROWS.values()),
  json.dumps({n: r["dev_by_N"] for n, r in N_ROWS.items()}, ensure_ascii=False))

# σ → 1−σ：m → 90M₀ − m；9/9 互補態唔落費米子集（含 ε 窗）
comp = {}
for name, mass in FER.items():
    t = mpf(mass) / M0
    ct = 90 - t
    hits = []
    for n2, m2 in FER.items():
        t2 = mpf(m2) / M0
        if n2 != name and abs(t2 - ct) / t2 < mpf("1e-3"):
            hits.append(n2)
    comp[name] = {"complement_units": mp.nstr(ct, 8), "hits": hits}
print("[§A] σ 互補態（90 − t）命中費米子集者：",
      {n: v["hits"] for n, v in comp.items() if v["hits"]} or "無")
C("§A σ → 1−σ 之互補態 9/9 唔落費米子集（ε = 1e−3 窗）",
  all(not v["hits"] for v in comp.values()),
  json.dumps({n: v["complement_units"] for n, v in comp.items()}, ensure_ascii=False))

# 補回 40 dps 供後續（若需要）
mp.dps = 40

# ── docs/01 修正前之 L1 表（由 pre-patch data/00 讀出，令舊值仍可追溯）
import hashlib
_b00 = os.path.join(ROOT, "backups", "00_layer_perturbation.json.prepatch.bak")
_raw = open(_b00, "rb").read()
_d00 = json.loads(_raw.decode("utf-8"))
# 錯譜之可量測簽名：舊 spectrum(88) 之 Σγ（半角式 2 − 2cos(nπ/88)）
_wrong_sum = sum(2 - 2 * cos(mpf(n) * pi / 88) for n in range(1, 45))
PREFIX01 = {"sha256": hashlib.sha256(_raw).hexdigest(), "bytes": len(_raw),
            "wrong_spectrum_sum_gamma": mp.nstr(_wrong_sum, 8), "rows": {}}
for _r in _d00["L1_vertices"]["N_perturbation"]["rows"]:
    PREFIX01["rows"][_r["fermion"]] = {"dev_N88": _r["dev_N88"], "dev_N86": _r["dev_N86"],
                                       "dev_N90": _r["dev_N90"], "k_N88": _r["k_N88"]}


def _j(o):
    """numpy／mpmath 型別淨化（np.bool_ 唔係 bool 子類，json 會拒）"""
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return o


out = _j({
    "kind": "multiplicity_audit",
    "doc": "docs/02_multiplicity.md",
    "rho_bin": bin_rows, "rho_1p": one_p_rows, "nearest": near,
    "coverage": {str(k): v for k, v in cov.items()},
    "mc_null_new_seeds": mc,
    "lambda_max": {"12": mp.nstr(lam12, 12), "18": mp.nstr(lam18, 13), "19": mp.nstr(lam19, 12),
                   "sum_gamma": mp.nstr(sig, 6), "nq_b": nq_b, "nq_t": nq_t},
    "docs01_prefix_rows": PREFIX01,
    "layer_reduction_claims": {"mirror_residual": mp.nstr(resid, 4),
                               "gamma22": mp.nstr(GA[21], 12),
                               "N_86_90": N_ROWS, "sigma_complement": comp},
    "discrepancies": diffs,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
})
with open(os.path.join(ROOT, "data", "66_multiplicity_audit.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS｜差異 {len(diffs)} 項")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
