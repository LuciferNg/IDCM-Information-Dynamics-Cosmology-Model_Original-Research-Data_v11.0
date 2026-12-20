#!/usr/bin/python3
# M60 R3 -- 回執核（M58 docs/07 + docs/04_r2_result 之可重建部分）
# Independent rebuild of everything in the M58 receipt that is cheap and decisive:
#   ① 判準 V(θ)=B0+B1cosθ+B2cos²θ 之全域極小落內點 ⟺ B2>0 ∧ |B1|<2B2   (exact, rational grid, no floats in decision)
#   ② 張力閉式 σ(r) = 2√2 f √B2 [sinθ0 − r(π−θ0)], θ0 = arccos(−r)  —— 由第一原理積分 σ=2∫√(2f²(V−Vmin))dθ 重建
#   ③ 互斥表自洽：σ(r)/σ(0) = sinθ0 − r(π−θ0)（逐行對表）
#   ④ 算術鏈：T_θ/T_c、m_θ/H_0、σ^(1/3)/界、σ 倍數、c_max
# 數值只用於積分／報告；判準（①）與代數恆等（③）全為有理／解析。
import os
import json
import math
from fractions import Fraction as Fr

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
NP = 0
NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


# ---------------------------------------------------------------- ① 判準（精確有理）
def V(B0, B1, B2, x):
    return B0 + B1 * x + B2 * x * x


bad = []
for B1 in [Fr(n, 2) for n in range(-6, 7)]:
    for B2 in [Fr(n, 2) for n in range(-4, 5)]:
        if B2 == 0:
            interior = False                       # linear in x: minimum on the boundary
            bound = (Fr(-1) if B1 > 0 else Fr(1)) if B1 != 0 else Fr(1)
            if V(0, B1, B2, -1) == V(0, B1, B2, 1):
                interior = False                   # flat: both endpoints (and all x) are minima
        else:
            xstar = -B1 / (2 * B2)
            interior = (-1 < xstar < 1) and B2 > 0
            if interior:
                vmin = V(0, B1, B2, xstar)
                if not (vmin < V(0, B1, B2, -1) and vmin < V(0, B1, B2, 1)):
                    bad.append((B1, B2, 'vertex not global min'))
            else:
                for xs in (Fr(-1), Fr(1)):
                    if V(0, B1, B2, xs) < min(V(0, B1, B2, -1), V(0, B1, B2, 1)):
                        bad.append((B1, B2, 'boundary not min'))
        crit = (B2 > 0) and (abs(B1) < 2 * B2)
        if crit != interior:
            bad.append((B1, B2, 'criterion mismatch', interior, crit))
ck('① 判準獨立重建：V 之全域極小落【內點】⟺ B2>0 ∧ |B1|<2B2（有理網格 13×9，逐點核極小位置）',
   not bad, bad[:4] if bad else '13x9 grid clean')

# 反例示範（說明舊判準 |B1|<2|B2| 會假報「破」）
false_pos = [(B1, B2) for B1 in [Fr(n, 2) for n in range(-6, 7)] for B2 in [Fr(n, 2) for n in range(-4, 0)]
             if abs(B1) < 2 * abs(B2)]
ck('①b 舊判準 |B1|<2|B2| 在 B2<0 之假報數 = %d（全屬 B2<0 ⟹ 內點為極大 ⟹ 實際未破）' % len(false_pos),
   len(false_pos) > 0 and all(b < 0 for _, b in false_pos), len(false_pos))
print('[INFO] 舊判準假報樣本:', [(str(a), str(b)) for a, b in false_pos[:6]])

# ---------------------------------------------------------------- ② 張力閉式重建（第一原理積分）
mp.mp.dps = 40


def sigma_numeric(r, N=400):
    """σ = 2 ∫_{θ0}^{π} sqrt(2 f² (V(θ) − V(θ0))) dθ, V = −cos²θ − 2r cosθ (f=1, B2=1, B1=2r)."""
    th0 = mp.acos(-r)
    B1 = 2 * r

    def Vv(t):
        # V = B2 cos²θ + B1 cosθ with B2 = 1, B1 = 2r  =>  minimum at cosθ = −r (B2 > 0)
        return mp.cos(t) ** 2 + B1 * mp.cos(t)
    vmin = Vv(th0)
    f = lambda t: mp.sqrt(2 * (Vv(t) - vmin))
    # 端點有 sqrt 型零 ⟹ 用 tanh-sinh 開端點
    return 2 * mp.quad(f, [th0, (th0 + mp.pi) / 2, mp.pi])


def sigma_closed(r, f=1, B2=1):
    th0 = mp.acos(-r)
    return 2 * mp.sqrt(2) * f * mp.sqrt(B2) * (mp.sin(th0) - r * (mp.pi - th0))


rows = []
worst = mp.mpf(0)
for r in [0, mp.mpf('0.5'), mp.mpf('0.9'), mp.mpf('0.99'), mp.mpf('0.999'), mp.mpf('-0.5'), mp.mpf('-0.9')]:
    s = sigma_numeric(r)
    sc = sigma_closed(r)
    rel = abs(s - sc) / abs(sc) if sc != 0 else abs(s)
    worst = max(worst, rel)
    rows.append((str(r), mp.nstr(s, 12), mp.nstr(sc, 12), mp.nstr(rel, 3)))
    print('[INFO] r=%-6s σ_num=%-16s σ_closed=%-16s rel=%s' % rows[-1])
ck('② 張力閉式由第一原理積分獨立重建（σ=2∫√(2f²(V−Vmin))dθ vs 2√2 f√B2[sinθ0−r(π−θ0)]），r∈{0,±0.5,0.9,0.99,0.999}',
   worst < mp.mpf('1e-12'), 'max rel = %s' % mp.nstr(worst, 3))

# ---------------------------------------------------------------- ③ 互斥表自洽（比例純代數）
TABLE = [(0, '35.152'), ('0.9', '10.918'), ('0.99', '3.44745'), ('0.999', '1.09002'),
         ('0.9999', '0.344688'), ('0.999999', '0.0344688')]
worst3 = 0
for rs, sig in TABLE:
    r = mp.mpf(str(rs))
    th0 = mp.acos(-r)
    ratio = mp.sin(th0) - r * (mp.pi - th0)
    pred = mp.mpf('35.152') * ratio ** (mp.mpf(1) / 3)
    rel = abs(pred - mp.mpf(sig)) / mp.mpf(sig)
    worst3 = max(worst3, float(rel))
    print('[INFO] r=%-8s 表值=%-10s 由 σ(r)/σ(0)=sinθ0−r(π−θ0) 預測=%s (rel %s)'
          % (rs, sig, mp.nstr(pred, 8), mp.nstr(rel, 3)))
ck('③ M58 互斥表逐行與閉式比例 sinθ0−r(π−θ0) 自洽（唯一外部輸入 = σ(0)^(1/3)=35.152）',
   worst3 < 5e-4, 'max rel = %.2e' % worst3)

# ---------------------------------------------------------------- ④ 算術鏈
v = mp.mpf('27.900248')      # MeV, M57
Tc = mp.mpf('36.53')         # MeV
H0 = mp.mpf('1.4376e-39')    # MeV
bound = mp.mpf('0.81')       # MeV, σ^(1/3) < 0.81 (Planck18+BK18 95%)

t_ratio = (Tc / v) ** 4
ck('④a T_θ<c·^(1/4)v < T_c ⟺ c < (T_c/v)^4 = 2.93878（M58 P1）',
   abs(t_ratio - mp.mpf('2.93878')) < 5e-6, mp.nstr(t_ratio, 8))

m_over_H = (2 * v) / H0
ck('④b m_θ/H_0 = 2v/H_0（c=1）= 3.882e40（M58 P3）',
   abs(m_over_H / mp.mpf('3.882e40') - 1) < 5e-4, mp.nstr(m_over_H, 6))

sig13_c1 = (mp.mpf(2) ** (mp.mpf(1) / 3)) * v
ck('④c σ^(1/3) = (2√c)^(1/3) v ⟹ c=1 時 35.152 MeV（M58 B4）',
   abs(sig13_c1 - mp.mpf('35.152')) < 5e-3, mp.nstr(sig13_c1, 8))

ck('④d 超界倍數 σ^(1/3)/0.81 = 43.4（σ 超 8.2e4 倍）',
   abs(sig13_c1 / bound - mp.mpf('43.4')) < 0.1
   and abs((sig13_c1 / bound) ** 3 / mp.mpf('8.2e4') - 1) < 0.05,
   (mp.nstr(sig13_c1 / bound, 4), mp.nstr((sig13_c1 / bound) ** 3, 3)))

c_max = ((bound / v) ** 3 / 2) ** 2      # σ^(1/3) = (2√c)^(1/3) v  ⟹  √c = (bound/v)^3/2  ⟹  c = [...]²
ck('④e 合界所需 c_max = [(0.81/v)^3/2]² = 1.497e-10（M58 B5；★首版同樣漏平方，修後與 M58 之記錄一致）',
   abs(c_max / mp.mpf('1.49693e-10') - 1) < 1e-3, mp.nstr(c_max, 6))

# ⑤ 我【未】重建者（明示）
print('')
print('[INFO] 本輪【未】重建（屬 M58 之推導，作外部輸入）：')
print('[INFO]   · f ↔ v 之正規化映射（σ=2√c v³ 之 2 與 v³ 由 V 之歸一化定）')
print('[INFO]   · CMB 界 σ^(1/3) < 0.81 MeV（Planck18+BK18, 95%）')
print('[INFO]   · 壁網絡 scaling 參數 A_DW 之不確定性（±20%）')
print('')

print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, '05_receipt_verify.json'), 'w') as f:
    json.dump({'rows': ROWS, 'summary': {'pass': NP, 'fail': NF},
               'table_rows': rows, 'c_max': mp.nstr(c_max, 8),
               'sigma13_c1': mp.nstr(sig13_c1, 10)}, f, indent=1, ensure_ascii=False, default=str)
if NF:
    raise SystemExit(1)