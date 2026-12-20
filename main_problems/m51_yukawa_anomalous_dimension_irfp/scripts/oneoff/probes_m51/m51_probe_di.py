import numpy as np
from scipy.special import gamma as G

# DI = int_{simplex} dx dy dz (det)^{-D/2} M^{D-3},  p^2 = 1
#   with x = s t, y = s(1-t), z = 1-s,  ds dt measure s ds dt
#   det = w = s[(1-s)+s*tau],  z*x*y = (1-s)*s*tau,  tau = t(1-t)
#   DI = int_0^1 ds int_0^1 dt  s^{1-D/2} [(1-s)+s*tau]^{3-3D/2} (1-s)^{D-3} tau^{D-3}
# 封閉式預測：DI = Gamma(D/2-1)^3 / Gamma(3D/2-3)

def sigmoid_sub(N, p):
    """u in [0,1] -> s in [0,1]，兩端皆 s~u^p，(1-s)~(1-u)^p"""
    x, w = np.polynomial.legendre.leggauss(N)
    u = 0.5*(x+1); wu = 0.5*w
    up = u**p; vm = (1-u)**p
    s = up/(up+vm)
    dsdu = p*(u**(p-1))*((1-u)**(p-1))/((up+vm)**2)
    return s, wu*dsdu

def DI_numeric(D, N=600, p=24):
    s, ws = sigmoid_sub(N, p)
    t, wt = sigmoid_sub(N, p)
    S, T = np.meshgrid(s, t, indexing='ij')
    WS = np.outer(ws, wt)
    tau = T*(1-T)
    base = (1-S) + S*tau
    with np.errstate(divide='ignore', invalid='ignore'):
        f = (S**(1-D/2))*(base**(3-3*D/2))*((1-S)**(D-3))*(tau**(D-3))
    f = np.where(np.isfinite(f), f, 0.0)
    return np.sum(f*WS)

def DI_exact(D):
    return G(D/2-1)**3 / G(3*D/2-3)

for D in [3.9, 3.6, 3.3, 3.1]:
    n = DI_numeric(D); e = DI_exact(D)
    print("D=%.2f  numeric=%.10f  exact=%.10f  ratio=%.8f" % (D, n, e, n/e))
