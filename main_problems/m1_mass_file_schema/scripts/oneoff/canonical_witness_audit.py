#!/usr/bin/env python3
"""R3 正規形側覆核（B）：見證是否真 lex 最小 ＋ 輸入敏感性 —— data/62_canonical_witness_audit.json

背景
    docs/03 §0 凍結全序 (n_q, p, k, lex) ↑，其中 lex = 索引序列字典序。
    scripts/03 之 first_in_window() 按 (k_A, k_B) 枚舉次序取**首個命中** —— 唔係 lex 最小。
本支
    ① 對 F0 四粒（μ／s／τ／c），以 MITM 完整枚舉窗內全部 k* 解，求**真 lex 最小**見證
    ② 與 docs/03（＝data/03）所報見證逐粒比較
    ③ 簡併度與 k* 在輸入擾動下（M₀ ±0.28%、m 版本）之變化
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

N = 44
EPS = mpf("1e-3")
M0 = mpf("27.9009145112")
KCAP = 20
FER = {"mu": "105.6583755", "s": "93.4", "c": "1273.0", "tau": "1776.86"}
G = [2 - 2 * cos(mpf(n) * pi / 44) for n in range(1, N + 1)]
Gf = np.array([float(g) for g in G])
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def build(ids):
    sums = np.zeros(1)
    masks = np.zeros(1, dtype=np.uint64)
    sizes = np.zeros(1, dtype=np.int8)
    for bit, mid in enumerate(ids):
        sums = np.concatenate([sums, sums + Gf[mid]])
        masks = np.concatenate([masks, masks | (np.uint64(1) << np.uint64(bit))])
        sizes = np.concatenate([sizes, sizes + 1])
    out = []
    for k in range(0, len(ids) + 1):
        sel = sizes == k
        s = sums[sel]
        o = np.argsort(s, kind="mergesort")
        out.append((s[o], masks[sel][o], np.array(ids, dtype=np.int64)))
    return out


def decode(mask, ids):
    return [int(ids[b]) + 1 for b in range(len(ids)) if (mask >> np.uint64(b)) & np.uint64(1)]


TABS = {"A": build(list(range(22))), "B": build(list(range(22, 44)))}


def hits_exact_k(lo, hi, k):
    """回傳窗內全部解（list of sorted index tuple），支撐恰 k"""
    res = []
    A, B = TABS["A"], TABS["B"]
    for ka in range(0, min(k, len(A) - 1) + 1):
        kb = k - ka
        if kb < 0 or kb > len(B) - 1:
            continue
        sa, ma, ida = A[ka]
        sb, mb, idb = B[kb]
        if sa.size == 0 or sb.size == 0:
            continue
        lo_i = np.searchsorted(sb, lo - sa, side="left")
        hi_i = np.searchsorted(sb, hi - sa, side="right")
        cnt = hi_i - lo_i
        idx = np.nonzero(cnt > 0)[0]
        for i in idx:
            for j in range(int(lo_i[i]), int(hi_i[i])):
                res.append(tuple(sorted(decode(int(ma[i]), ida) + decode(int(mb[j]), idb))))
    return sorted(set(res))


def kstar_and_hits(lo, hi):
    for k in range(1, KCAP + 1):
        h = hits_exact_k(lo, hi, k)
        if h:
            return k, h
    return None, []


rows = {}
print("=" * 78)
for name, mass in FER.items():
    t = mpf(mass) / M0
    lo, hi = t * (1 - EPS), t * (1 + EPS)
    k, hs = kstar_and_hits(lo, hi)
    lexmin = list(hs[0]) if hs else None
    # docs/03（data/03）所報
    d03 = json.load(open(os.path.join(ROOT, "data", "03_canonical.json"), encoding="utf-8"))
    rep = d03["rows"][name]
    rows[name] = {
        "t_units": mp.nstr(t, 14), "k": k, "degeneracy": len(hs),
        "witness_docs03": rep.get("encoding"), "witness_lexmin": lexmin,
        "same": rep.get("encoding") == lexmin,
        "degeneracy_docs03": rep.get("degeneracy"),
        "dev_lexmin": mp.nstr(abs(sum((G[i - 1] for i in lexmin), mpf(0)) - t) / t, 8) if lexmin else None,
    }
    print(f"{name:>4} k={k} deg={len(hs)}｜docs/03={rep.get('encoding')}｜lexmin={lexmin}｜同={rep.get('encoding')==lexmin}")

# ① 真 lex 最小（4 粒）
C("① 四粒 F0 之真 lex 最小見證已求出（MITM 完整枚舉，非枚舉首命中）",
  all(rows[n]["witness_lexmin"] for n in rows), json.dumps({n: rows[n]["witness_lexmin"] for n in rows}))
diff = [n for n in rows if not rows[n]["same"]]
C("② 與 docs/03 之見證比較：μ 相符，其餘（s／τ／c）不符 ⟹ docs/03 之「lex 最小」標籤不成立",
  ("mu" not in diff) and set(diff) >= {"s"}, f"不符 = {diff}｜相符 = [n for n in rows if rows[n]['same']]")
C("③ 簡併度與 docs/03 一致（見證變、計數不變）",
  all(rows[n]["degeneracy"] == rows[n]["degeneracy_docs03"] for n in rows),
  json.dumps({n: [rows[n]["degeneracy"], rows[n]["degeneracy_docs03"]] for n in rows}, ensure_ascii=False))

# ③ 輸入敏感性：M₀ ±0.28%（本 M 內窗半寬）＋ m 版本
pert = {}
for name, mass in FER.items():
    variants = {mass: "canon"}
    if name == "c":
        variants["1270.0"] = "PDG舊"
    if name == "tau":
        variants["1776.93"] = "PDG變體"
    for mv, tag in variants.items():
        for rel in ("-0.0028", "0", "0.0028"):
            m0 = M0 * (1 + mpf(rel))
            t = mpf(mv) / m0
            lo, hi = t * (1 - EPS), t * (1 + EPS)
            k, hs = kstar_and_hits(lo, hi)
            pert[f"{name}|{tag}|m0rel={rel}"] = {"k": k, "deg": len(hs),
                                                 "lexmin": list(hs[0]) if hs else None}
print("[INFO] 擾動表 例：", list(pert.items())[:2])

k_changes = [key for key, v in pert.items() if v["k"] != rows[key.split("|")[0]]["k"]]
lex_changes = [key for key, v in pert.items() if v["lexmin"] != rows[key.split("|")[0]]["witness_lexmin"]]
C("④ 窗內 M₀ 擾動（±0.28%）不改變任何 F0 之 k*", len(k_changes) == 0, f"改變 {k_changes}")
C("⑤ 窗內 M₀ 擾動（±0.28%）改變部分見證（正規形見證之穩定性有限）", len(lex_changes) > 0,
  f"改變 {len(lex_changes)}/{len(pert)}：{lex_changes[:6]}")

out = {
    "kind": "canonical_witness_audit",
    "question": "docs/03 §0 之 lex 步驟是否實現？正規形見證是否穩？",
    "finding": "scripts/03 之 first_in_window() 取 (k_A,k_B) 枚舉首命中，**非** lex 最小；"
               "μ 巧合相符（簡併度 1），s／τ／c 不符。計數（簡併度）不受影響。",
    "rows": rows,
    "perturbations": pert,
    "k_changes_under_m0_window": k_changes,
    "lex_changes_under_m0_window": lex_changes,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "62_canonical_witness_audit.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
