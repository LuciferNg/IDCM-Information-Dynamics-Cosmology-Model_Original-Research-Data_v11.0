#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
66_r62_axis_labeling.py — R62：軸標籤裁決（v_r 究竟係 3 重軸抑或 5 重軸）

背景：M57 R20 用【我方基、我方 v_r】算其 ev_φ 得 r = 2；其同一份結果之表列「v₅ 2｜v₃ 3」
      與我方 R42 §三「v₅ = 2｜v₃ = 3」完全同值。⟹ 疑似只係【標籤錯位】，非數學衝突。
      本腳本只判標籤：v_r 之穩定子階、其所屬軸類（3 重／5 重），及 MF 作用後之去向。

判準凍結：
 A1 A₅ 由 g₃=(4,1,0,3,2)、g₅=(3,2,4,1,0) 生成；群的階必須恰 60
 A2 v_r = fix(R5[g₃])；Stab(v_r) = {h ∈ A₅ : ρ(h)v_r = v_r}；|Stab| ∈ {6 (D₃, 3 重軸), 10 (D₅, 5 重軸), 其餘}
 A3 3 重軸 ⟹ 其穩定子含 6 個元素且含階 3 元素；5 重軸 ⟹ 含 10 個元素且含階 5 元素
 A4 MF = 120I − 20J（R59 G2 已核）；MF·v_r 必須落於 v_l 射線（−60 v_l）⟹ 屬對偶點
 A5 判詞：若 |Stab(v_r)| = 6 ⟹ v_r 係 3 重軸 ⟹ 按 M57 自家表 v₃ ⟹ 3，其「v_r ⟹ 2」與其表自相矛盾
          （則衝突屬其計算／正規化，非我方秩定義）
"""
import json, os, itertools
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

G3 = (4, 1, 0, 3, 2)
G5 = (3, 2, 4, 1, 0)


def perm_mul(a, b):
    # (a∘b)(i) = a[b[i]]
    return tuple(a[b[i]] for i in range(5))


def perm_inv(a):
    inv = [0] * 5
    for i, v in enumerate(a):
        inv[v] = i
    return tuple(inv)


def order(p):
    e = (0, 1, 2, 3, 4)
    q, k = p, 1
    while q != e:
        q = perm_mul(q, p)
        k += 1
        if k > 60:
            raise RuntimeError
    return k


def gen_group():
    e = (0, 1, 2, 3, 4)
    seen = {e}
    frontier = [e]
    gens = [G3, G5]
    while frontier:
        nxt = []
        for x in frontier:
            for g in gens:
                y = perm_mul(g, x)
                if y not in seen:
                    seen.add(y)
                    nxt.append(y)
        frontier = nxt
    return sorted(seen)


def rep(theta):
    """R5[θ]：R59 交付之 5-irrep 矩陣（θ 為 5 點排列）。"""
    # R5[g] = P_g · (I − (1/5)J) 型？—— R59 給出之兩個生成元矩陣為整數 0/±1，
    # 由此反推：R5[θ] = M_θ − M_θ·(全 1 行)/5 之整數化版本不可行 ⟹ 改用直接建構：
    # 5-rep = 1 ⊕ 4 之「置換表示去除 trivial」再嵌入，與 R59 整數矩陣同一相似類。
    # 為與 R59 完全一致，這裡用 R59 的兩生成元矩陣並以群運算展開。
    raise NotImplementedError


def build_rep():
    """以 R59 之兩生成元矩陣（整數）建立全群 60 個 5×5 矩陣。"""
    R3 = [[0, 0, 0, 1, -1],
          [0, 0, 0, 0, -1],
          [1, 0, 0, 0, -1],
          [0, 0, 1, 0, -1],
          [0, 1, 0, 0, -1]]
    R5m = [[0, 1, 0, 0, 0],
           [0, 0, 0, 1, 0],
           [1, 0, 0, 0, 0],
           [0, 0, 0, 0, 1],
           [0, 0, 1, 0, 0]]

    def mul(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(5)) for j in range(5)] for i in range(5)]

    I = [[1 if i == j else 0 for j in range(5)] for i in range(5)]
    # 由 (R5,G5) 與 (R5,G3) 之對應：以排列矩陣生成群，再以 {g ↦ R(g)} 同態對映
    # 直接做法：以 R3 為 ρ(G3)、R5m 為 ρ(G5)，用同一個 BFS（同一字）逐元素合成
    key0 = tuple(map(tuple, I))
    mats = {key0: ()}
    frontier = [key0]
    while frontier:
        nxt = []
        for k in frontier:
            M0 = [list(r) for r in k]
            for sym, M in (("3", R3), ("5", R5m)):
                M2 = mul(M, M0)
                k2 = tuple(map(tuple, M2))
                if k2 in mats:
                    continue
                mats[k2] = mats[k] + (sym,)
                nxt.append(k2)
        frontier = nxt
    return mats, I


def matvec(M, v):
    return [sum(M[i][j] * v[j] for j in range(5)) for i in range(5)]


checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


G = gen_group()
rec("A1", "A₅ 階 = 60", len(G) == 60, f"|⟨g₃,g₅⟩| = {len(G)}；ord(g₃)={order(G3)}, ord(g₅)={order(G5)}")

uniq, I = build_rep()
rec("A2", "5-irrep 60 個互異矩陣", len(uniq) == 60, f"互異矩陣 = {len(uniq)}（若 < 60 則兩生成元非同態）")

# 穩定子：對每個排列 θ（經由同態對應不變）—— 這裡改用「矩陣層」判定：
# Stab(v) = {M : Mv = v}
mats = [list(map(list, k)) for k in uniq.keys()]
vr = (1, 0, 1, 1, 0)
st = [M for M in mats if matvec(M, list(vr)) == list(vr)]
rec("A3", "|Stab(v_r)|", len(st) in (6, 10), f"|Stab(v_r)| = {len(st)}（6 = D₃ 型 3 重軸；10 = D₅ 型 5 重軸）")

# 5 重軸偵測：找 orbit 長度 12 之向量（5 重軸：60/10 = 6？實為 12）
def orbit_size(v):
    s = set()
    for M in mats:
        s.add(tuple(matvec(M, list(v))))
    return len(s)


orb = orbit_size(vr)
rec("A4", "v_r 之 orbit 長度", orb in (6, 10, 12), f"|Orbit(v_r)| = {orb}（60/|Stab| = {60//len(st)}）")

# MF = 120I − 20J；MF·v_r
J = [[1] * 5 for _ in range(5)]
MF = [[120 * I[i][j] - 20 * J[i][j] for j in range(5)] for i in range(5)]
mfr = matvec(MF, list(vr))
vl = (-1, 1, -1, -1, 1)
ok = all(mfr[i] == -60 * vl[i] for i in range(5))
rec("A5", "MF·v_r = −60·v_l（對偶點）", ok, f"MF·v_r = {tuple(mfr)}；−60v_l = {tuple(-60*x for x in vl)}")

# 幾個參考軸之 orbit
cands = {"(1,0,1,1,0)=v_r": vr, "(1,1,1,1,1)": (1, 1, 1, 1, 1), "(−1,1,−1,−1,1)=v_l": vl}
axes = {k: {"orbit": orbit_size(v), "stab": len([M for M in mats if matvec(M, list(v)) == list(v)])} for k, v in cands.items()}

npass = sum(c["ok"] for c in checks)
out = {"script": "66_r62_axis_labeling.py", "n_total": len(checks), "n_pass": npass,
       "n_fail": len(checks) - npass, "checks": checks,
       "vr": list(vr), "stab_size": len(st), "orbit": orb, "axes": axes,
       "verdict": ("v_r 係 3 重軸（D₃，|Stab|=6）⟹ 按 M57 自家表 v₃ ⟹ 3；其『v_r ⟹ 2』與其表矛盾"
                   if len(st) == 6 else
                   ("v_r 係 5 重軸（D₅，|Stab|=10）⟹ 其 2 與我方 v₅ = 2 一致，衝突純屬標籤" if len(st) == 10 else "其他"))}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "66_r62_axis_labeling.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={npass} FAIL={len(checks)-npass} checks={len(checks)}")
print("VERDICT:", out["verdict"])
