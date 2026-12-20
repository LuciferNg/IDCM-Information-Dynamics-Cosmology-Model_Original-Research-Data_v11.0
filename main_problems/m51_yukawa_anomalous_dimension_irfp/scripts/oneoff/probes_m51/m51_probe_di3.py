import numpy as np
from scipy.special import gamma as G

# Monte-Carlo（分塊）求 DI = int ds dt s^{1-D/2}[(1-s)+s t(1-t)]^{3-3D/2}(1-s)^{D-3}(t(1-t))^{D-3}
# 用 s = u^p（p 選至 s^{1-D/2}ds 之端點指數 ≈ 0）、t = v
rng = np.random.default_rng(20261219)

def DI_mc(D, p=20, nchunk=20, nper=1_000_000):
    tot = 0.0; tot2 = 0.0; n = 0
    for _ in range(nchunk):
        u = rng.random(nper); v = rng.random(nper)
        s = u**p
        dsdu = p*u**(p-1)
        t = v
        tau = t*(1-t)
        base = (1-s) + s*tau
        with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
            f = (s**(1-D/2))*(base**(3-3*D/2))*((1-s)**(D-3))*(tau**(D-3))*dsdu
        f = np.where(np.isfinite(f), f, 0.0)
        tot += f.sum(); tot2 += (f**2).sum(); n += nper
    mean = tot/n
    var = tot2/n - mean**2
    return mean, np.sqrt(max(var, 0.0)/n)

def DI_exact(D):
    return G(D/2-1)**3/G(3*D/2-3)

for D in [3.9, 3.6, 3.2]:
    m, se = DI_mc(D)
    e = DI_exact(D)
    print("D=%.2f  MC=%.6f ± %.6f  exact=%.6f  ratio=%.5f ± %.5f" % (D, m, se, e, m/e, se/e))
