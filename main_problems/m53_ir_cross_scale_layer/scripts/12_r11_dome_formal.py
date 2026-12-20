#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R11 — XC5：穹頂假說（H1 存活形態）之形式化
判據（跑前凍結）：
  Z46 精確：觀測量 (X,Y) 對整體標度 λ→cλ 不變；且形狀動力學（u,v 之流）與 λ₁ 完全解耦
            ⟹ 「絕對標度」在本扇區為【純記帳變量】（可證，非假設）
  Z47 數值：H_u/H_v 為流之【運動常數】（多 t、多 r，偏差 < 1e−12）⟹ 形狀動力學可積
  Z48 數值：「層數 = 計數」—— ln(1/u)、ln(1/v) 對 τ 線性且【斜率相同】⟹ 層數係序數非尺度；
            並列 PDG 之層數（純數）
  Z49 判詞：穹頂假說之形式陳述（可證部分 vs 仍未證部分，逐條標明）
用法：/usr/bin/python3 -u scripts/12_r11_dome_formal.py
"""
import json
import os

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ Z46 精確：標度盲 ＋ 形狀／標度解耦 ═══════════════════════════
c, lam, u_, v_, k_ = sp.symbols("c lambda_1 u v kappa", positive=True)


def inv3(L, a, b):
    e1 = L * (1 + a + b)
    e2 = L ** 2 * (a + b + a * b)
    e3 = L ** 3 * a * b
    return e1, e2, e3


e1, e2, e3 = inv3(lam, u_, v_)
X = e2 / e1 ** 2
Y = e3 / e1 ** 3
Xc = e2.subs(lam, c * lam) / e1.subs(lam, c * lam) ** 2
Yc = e3.subs(lam, c * lam) / e1.subs(lam, c * lam) ** 3
scale_blind = (sp.simplify(Xc - X) == 0) and (sp.simplify(Yc - Y) == 0)
# 形狀流不含 λ₁（除共同正因子）⟹ 形狀與標度解耦
S_ = lam ** 2 * (1 + u_ ** 2 + v_ ** 2)
d1 = k_ * (3 * lam ** 3 + 2 * S_ * lam)
d2 = k_ * (3 * (u_ * lam) ** 3 + 2 * S_ * (u_ * lam))
du = sp.simplify(sp.expand((d2 * lam - u_ * lam * d1) / lam ** 2))
decoupled = (sp.simplify(du - 3 * k_ * lam ** 2 * u_ * (u_ ** 2 - 1)) == 0) and (not du.has(1 / lam))
chk("Z46 精確：觀測量 (X,Y) 對 λ→cλ 不變；形狀流 = 3κλ₁²·u(u²−1) 只含【共同正因子】λ₁²⟹ 形狀與標度解耦",
    bool(scale_blind and decoupled),
    {"scale_blind": bool(scale_blind), "du/dt": str(du),
     "verdict": "絕對標度在本扇區為【純記帳變量】（可證，非假設）"})

# ══ Z47 數值：H_u/H_v 為運動常數 ════════════════════════════════
mp.mp.dps = 40
S5m = mp.sqrt(5)
KAPPA = mp.mpf(1) / (16 * mp.pi ** 2)


def fam(rv):
    A, B = mp.mpf(1), mp.mpf(rv)
    cc = (mp.mpf(3) / 2 + S5m / 2) * A - (mp.mpf(7) / 2 + 3 * S5m / 2) * B
    dd = (2 + 3 * S5m / 5) * A - (3 + 9 * S5m / 5) * B
    ee = (1 + 2 * S5m / 5) * A - (2 + 6 * S5m / 5) * B
    return [[A, B, cc], [B, dd, ee], [cc, ee, dd]]


def ev(M):
    A = mp.matrix([[M[i][j] for j in range(3)] for i in range(3)])
    E, ER = mp.eig(A)
    return [mp.re(E[i]) for i in range(3)]


def _G(s, yy):
    S = sum(x ** 2 for x in yy)
    return [-KAPPA * (3 * x ** 3 + 2 * S * x) for x in yy]


def H(uu):
    return uu ** 2 / (1 - uu ** 2)


out47 = {}
ok47 = True
for lbl, rv in (("0.7", mp.mpf("0.7")), ("phi/4", mp.mpf(1) / 8 + S5m / 8), ("-2.5", mp.mpf("-2.5"))):
    y0 = ev(fam(rv))
    ode = mp.odefun(_G, 0, list(y0), tol=mp.mpf(10) ** -30)
    u0, v0 = y0[1] / y0[0], y0[2] / y0[0]
    ref = H(u0) / H(v0)
    rows = {}
    for t in (mp.mpf(-1), mp.mpf(-10), mp.mpf(-40)):
        y = [ode(-t)[i] for i in range(3)]
        uu, vv = y[1] / y[0], y[2] / y[0]
        r = H(uu) / H(vv)
        rows[mp.nstr(t, 4)] = {"H_u/H_v": mp.nstr(r, 12), "dev": mp.nstr(abs(r / ref - 1), 3)}
        ok47 &= abs(r / ref - 1) < mp.mpf(10) ** -12
    out47[lbl] = rows
chk("Z47 數值（40 dps）：H_u/H_v 為運動常數（3 個 r × 3 個 t，相對偏差 < 1e−12）", bool(ok47), out47)

# ══ Z48 數值：「層數 = 計數」——兩支對數【同步】（Δln|H_u| = Δln|H_v|）══════
# 由 T-M53-J：H_u = H_u0·e^{2τ}、H_v = H_v0·e^{2τ} ⟹ Δln|H| 對兩支【相同】且 = 2Δτ
out48 = {}
ok48 = True
rv = mp.mpf("0.7")
y0 = ev(fam(rv))
ode = mp.odefun(_G, 0, list(y0), tol=mp.mpf(10) ** -30)
ts = [mp.mpf(-3), mp.mpf(-9), mp.mpf(-27), mp.mpf(-81)]
vals = []
for t in ts:
    y = [ode(-t)[i] for i in range(3)]
    vals.append((mp.log(abs(H(y[1] / y[0]))), mp.log(abs(H(y[2] / y[0])))))
diffs = [(vals[i][0] - vals[i - 1][0], vals[i][1] - vals[i - 1][1]) for i in range(1, len(vals))]
ok48 = all(abs(a - b) < mp.mpf(10) ** -10 for a, b in diffs)
# PDG 之層數（純數，無尺度）
PDG = {"m_t/m_u": 162.5 / 0.00216, "m_t/m_c": 162.5 / 1.27, "m_b/m_d": 4.18 / 0.00467,
       "m_b/m_s": 4.18 / 0.0934, "m_tau/m_e": 1.77686 / 0.000511, "m_tau/m_mu": 1.77686 / 0.10566}
out48 = {"Δln|H_u| vs Δln|H_v|": [[mp.nstr(a, 10), mp.nstr(b, 10)] for a, b in diffs],
         "note": "兩支 Δln|H| 逐段相等 ⟹ 共用同一計數單位（=2Δτ）⟹ 層數係 τ 之計數（序數），不掛尺度",
         "PDG 層數（純數 ln 比值）": {k: round(mp.log(v), 4) for k, v in PDG.items()}}
chk("Z48 數值：兩支 Δln|H| 逐段【相等】（偏差 < 1e−10）⟹ 同一計數單位 ⟹ 「層」為序數計數；並列 PDG 層數（純數）",
    bool(ok48), out48)

# ══ Z49 判詞 ══════════════════════════════════════════════════
verdict = ("穹頂假說之形式陳述（本扇區）："
           "① 【可證】觀測量皆為形狀之函數，形狀動力學與整體標度解耦 ⟹ 絕對標度 = 純記帳（Z46）；"
           "② 【可證】形狀動力學可積，H_u/H_v 為運動常數（Z47）；"
           "③ 【可證】層數 = 同一 τ 之計數，兩支比率共用（Z48）⟹ 「中間幾十層天然隱藏」= τ-重標度下無不變內容；"
           "④ 【未證】此結構與引力／幾何標度之連接（需 O38 標度指派，屬 XC2/XC4）。"
           "⑤ 【已否證】H1 之素樸讀法（t=0 歸一化為零）—— 見 Z20。")
chk("Z49 判詞：穹頂假說形式化（可證三條 ＋ 未證一條 ＋ 已否證一條）",
    bool(scale_blind and decoupled and ok47 and ok48), verdict)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "12_r11_dome_formal.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z47": out47, "Z48": out48, "verdict": verdict}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")