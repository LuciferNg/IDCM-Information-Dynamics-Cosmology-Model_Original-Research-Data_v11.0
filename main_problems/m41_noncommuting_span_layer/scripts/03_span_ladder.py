#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/03 — 承載力階梯（T1，mpmath 50 dps ＋ 精確零化度 ＋ 殘差憑證）

譜分類（關鍵）：
  · 整數候選：零化度由【精確秩】決定（mod p，雙質數）；不靠浮點阈。
  · ℤ[φ]-加權候選：nullity(D M D) = nullity(M)（D 可逆之定理）⟹ 已知精確。
  · λmin⁺ = 「取最大的 rank 個正特徵值」之最小者（自動排除數值偽零）。

T1 兩讀法（§四 原文「0 特徵值 ⟹ 即時物理死」有歧義，兩種皆報）：
  R-a 嚴格：任何 0 特徵值 ⟹ 死。
  R-b 譜商（M38／M33 之實際用法：零模 = 平移模，質量譜取 n ≥ 1）：span 用正譜。
  判讀採 R-b 為主，R-a 作獨立旁證 —— 兩者皆 negative 時結論不依賴讀法。
輸出：data/03_span.json、logs/03.txt
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
mp.mp.dps = 50
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


CHECKS = []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


N = C.N
PHI = (1 + mp.sqrt(5)) / 2
TAU_E = mp.mpf("3477.2282800190")
TU = mp.mpf("79949.0740740741")
PRIMES = (1000000007, 998244353)


def rank_modp(A, p):
    A = np.array(A, dtype=np.int64) % p
    m, n = A.shape
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i, c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[[r, piv]] = A[[piv, r]]
        A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        col = A[:, c].copy()
        col[r] = 0
        nz = np.nonzero(col)[0]
        if nz.size:
            A[nz] = (A[nz] - np.outer(col[nz], A[r])) % p
        r += 1
        if r == m:
            break
    return r


def mpmat(A):
    return mp.matrix([[mp.mpf(int(x)) for x in row] for row in np.asarray(A)])


def spec_sym(M):
    w, Q = mp.eigsy(M)
    n = len(w)
    res = mp.mpf(0)
    for k in range(n):
        v = [Q[i, k] for i in range(n)]
        Mv = [sum(M[i, j] * v[j] for j in range(n)) for i in range(n)]
        r = max(abs(Mv[i] - w[k] * v[i]) for i in range(n))
        res = max(res, r / max(abs(w[k]), mp.mpf(1)))
    return [w[i] for i in range(n)], res, n


def build(cand):
    kind, base = cand["kind"], cand["base"]
    if kind == "grad":
        a = C.GRADINGS[cand["grading"]]
        d = [PHI ** int(x) for x in a]
        B = C.GEN[base]
        M = mp.matrix(N, N)
        for i in range(N):
            for j in range(N):
                if B[i, j]:
                    M[i, j] = d[i] * mp.mpf(int(B[i, j])) * d[j]
        return M
    if kind == "gradA":
        a = C.GRADINGS[cand["grading"]]
        d = [PHI ** int(x) for x in a]
        B = C.GEN[base]
        M = mp.matrix(N, N)
        for i in range(N):
            for j in range(N):
                if B[i, j]:
                    M[i, j] = d[i] * d[j]
        return M
    if kind == "mat":
        A = C.K + C.L_dbl if base == "K+L_dbl" else C.GEN[base]
        return mpmat(A)
    raise KeyError(kind)


say("=" * 96)
say("M41 scripts/03 — 承載力階梯（T1：span ≥ 3477.22828002）＋ 精確零化度")
say("=" * 96)

# ---------- 精確零化度（整數生成元） ----------
nullity_int = {}
for nm in ("K", "A_dbl", "A_tpl", "A_union", "L_dbl", "L_union"):
    rs = {rank_modp(C.GEN[nm], p) for p in PRIMES}
    assert len(rs) == 1, (nm, rs)
    nullity_int[nm] = N - rs.pop()
say("[N] 精確零化度（rank mod 雙質數，兩質數一致）：")
for k, v in nullity_int.items():
    say(f"     {k:8s} nullity = {v}")
nullity_int["K+L_dbl"] = nullity_int["K"]  # K+L_dbl 另行核
rs = {rank_modp(C.K + C.L_dbl, p) for p in PRIMES}
assert len(rs) == 1
nullity_int["K+L_dbl"] = N - rs.pop()
say(f"     K+L_dbl  nullity = {nullity_int['K+L_dbl']}")
for nm in ("A_dbl", "A_tpl"):
    Cm = C.K @ C.GEN[nm] - C.GEN[nm] @ C.K
    rs = {rank_modp(Cm, p) for p in PRIMES}
    assert len(rs) == 1
    nullity_int["comm_" + nm] = N - rs.pop()
    say(f"     [K,{nm}] nullity = {nullity_int['comm_'+nm]}（反對稱 ⟹ 必偶）")

chk("N1", nullity_int["K"] == 1, "K 之零化度 = 1（平移模；與 M38 之 n ≥ 1 譜用法一致）")
chk("N2", all(nullity_int["comm_" + nm] % 2 == 0 for nm in ("A_dbl", "A_tpl")),
    "交換子矩陣（實反對稱）零化度皆偶 ⟹ 秩檢自洽")

# ---------- 逐候選 ----------
rows = []
for cand in C.FROZEN:
    cid = cand["id"]
    if cand.get("blocked"):
        rows.append({"id": cid, "status": "T2-blocked", "note": cand["dof_reason"]})
        say(f"\n[{cid}] 跳過（T2 死：載體認同需 88!/120 種選擇）")
        continue
    kind = cand["kind"]
    if kind == "comm":
        A = C.GEN[cand["base"]]
        Cm = C.K @ A - A @ C.K
        CtC = mpmat(Cm.T @ Cm)
        w2, res, n = spec_sym(CtC)
        sig = sorted(mp.sqrt(max(x, mp.mpf(0))) for x in w2)
        nullity = nullity_int["comm_" + cand["base"]]
        full = sig
    else:
        M = build(cand)
        w, res, n = spec_sym(M)
        nullity = nullity_int[cand["base"]]
        full = sorted(w)
    rank = N - nullity
    # 數值零：|λ| ≤ scale·1e-20（與精確零化度核對個數，自洽才 certified）
    scale = max((abs(x) for x in full), default=mp.mpf(0))
    thr = scale * mp.mpf("1e-20")
    nz = [x for x in full if abs(x) > thr]
    nzero_num = len(full) - len(nz)
    countmatch = (nzero_num == nullity)
    pos = [x for x in nz if x > 0]
    lam_max = max(pos) if pos else mp.mpf(0)
    lam_min = min(pos) if pos else mp.mpf(0)
    span = (lam_max / lam_min) if pos and lam_min > 0 else mp.inf
    certified = bool(pos) and countmatch and (res * lam_max <= mp.mpf("0.01") * lam_min)
    strict_dead = (nullity > 0)
    ok_t1 = (span >= TAU_E) and (not strict_dead)
    ok_t1_rb = (span >= TAU_E) and certified
    rows.append({"id": cid, "kind": kind, "nullity_exact": int(nullity), "rank": int(rank),
                 "n_zero_numeric": int(nzero_num), "n_pos_used": len(pos),
                 "lam_min_pos": mp.nstr(lam_min, 20), "lam_max": mp.nstr(lam_max, 20),
                 "span": mp.nstr(span, 20), "span_float": float(span) if pos else None,
                 "residual": mp.nstr(res, 3), "certified": certified, "count_match": bool(countmatch),
                 "T1_rb_span_ok": bool(ok_t1_rb), "T1_ra_strict_ok": bool(ok_t1),
                 "pass_T1_rb": bool(ok_t1_rb)})
    say(f"\n[{cid}] kind={kind}｜nullity = {nullity}（精確）｜數值零 {nzero_num}｜正譜 {len(pos)}")
    say(f"      λmin⁺ = {mp.nstr(lam_min, 12)}｜λmax = {mp.nstr(lam_max, 12)}｜殘差 {mp.nstr(res, 3)}"
        f"｜零數吻合 = {countmatch}｜可證 = {certified}")
    say(f"      span = {mp.nstr(span, 10)}｜R-b(span≥3477 ∧ 可證) = {'✅' if ok_t1_rb else '🔴'}"
        f"｜R-a(無零模) = {'✅' if not strict_dead else '🔴'}")

# ---------- 匯總 ----------
say("\n" + "-" * 96)
rb = [r["id"] for r in rows if r.get("pass_T1_rb")]
ra = [r["id"] for r in rows if r.get("T1_ra_strict_ok")]
say(f"R-b（譜商讀法）通過 T1 者：{rb}")
say(f"R-a（嚴格無零模）通過 T1 者：{ra}")
chk("T1-rb", len(rb) > 0, f"R-b：T1 非空（{rb}）⟹ 承載力非牆，須由 T1′／T2 判")
chk("T1-ra", len(ra) == 0, "R-a：T1 空 ⟹ 嚴格讀法下全部候選即時物理死（獨立旁證）")
chk("T1-span", not any(r.get("certified") and float(r["span_float"]) >= float(TU)
                       for r in rows if r.get("span_float")),
    "無【數值可證】之候選 span ≥ t/u 阈 79,949 ⟹ t/u 通道無候選（不可證者另列）")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "03_span_ladder.py", "dps": 50,
           "thresholds": {"tau_e": mp.nstr(TAU_E, 14), "t_u": mp.nstr(TU, 14)},
           "nullity_exact": nullity_int, "rows": rows, "checks": CHECKS,
           "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "03_span.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "03.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/03_span.json｜logs/03.txt")
sys.exit(0 if npass == len(CHECKS) else 1)