import numpy as np
from scipy.special import gamma as G

# DI = int_{simplex} (det)^{-D/2} M^{D-3},  p^2 = 1
#   變數：x = s t, y = s(1-t), z = 1-s ；測度 s ds dt
#   det = w = s[(1-s) + s*tau],  zxy = (1-s) s tau,  tau = t(1-t)
#   積分 = int_0^1 ds int_0^1 dt  s^{1-D/2} [(1-s)+s tau]^{3-3D/2} (1-s)^{D-3} tau^{D-3}
# ★ 扇形分解：t ↔ 1-t 對稱 ⟹ 只算 t <= 1-s 之三角（t = (1-s)v），乘 2
#   ⟹ 角點重疊奇異被分解，(1-s) 之指數變 D/2-2（|exp| < 1）

def sig(N, p):
    x, w = np.polynomial.legendre.leggauss(N)
    u = 0.5*(x+1); wu = 0.5*w
    up = u**p; vm = (1-u)**p
    s = up/(up+vm)
    dsdu = p*(u**(p-1))*((1-u)**(p-1))/((up+vm)**2)
    return s, wu*dsdu

def DI_sector(D, N=800, ps=20, pv=2):
    s, ws = sig(N, ps)
    v, wv = sig(N, pv)
    S, V = np.meshgrid(s, v, indexing='ij')
    W = np.outer(ws, wv)
    T = (1-S)*V
    tau = T*(1-T)
    base = (1-S) + S*tau
    f = (S**(1-D/2))*(base**(3-3*D/2))*((1-S)**(D-3))*(tau**(D-3))*(1-S)
    return 2.0*np.sum(f*W)

def DI_exact(D):
    return G(D/2-1)**3/G(3*D/2-3)

for D in [3.95, 3.9, 3.6, 3.3, 3.05]:
    n = DI_sector(D); e = DI_exact(D)
    print("D=%.2f  numeric=%.10f  exact=%.10f  ratio=%.9f" % (D, n, e, n/e))
