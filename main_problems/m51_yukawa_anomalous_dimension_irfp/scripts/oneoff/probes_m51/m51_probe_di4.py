import numpy as np
from scipy.special import gamma as G

# ★ 修正：z*x*y = (1-s) * s^2 * tau（先前漏了 s^2）
#   plain integral = pi^D Gamma(3-D) * DI
#   DI = int_0^1 ds int_0^1 dt  s^{D/2-2} [(1-s)+s tau]^{3-3D/2} (1-s)^{D-3} tau^{D-3}
#   封閉式預測：DI = Gamma(D/2-1)^3 / Gamma(3D/2-3)
rng = np.random.default_rng(20261219)

def DI_mc(D, p=6, nchunk=12, nper=1_000_000):
    tot = 0.0; tot2 = 0.0; n = 0
    for _ in range(nchunk):
        u = rng.random(nper); v = rng.random(nper)
        s = u**p; dsdu = p*u**(p-1)
        t = v
        tau = t*(1-t)
        base = (1-s) + s*tau
        with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
            f = (s**(D/2-2))*(base**(3-3*D/2))*((1-s)**(D-3))*(tau**(D-3))*dsdu
        f = np.where(np.isfinite(f), f, 0.0)
        tot += f.sum(); tot2 += (f**2).sum(); n += nper
    mean = tot/n
    return mean, np.sqrt(max(tot2/n - mean**2, 0.0)/n)

def DI_exact(D):
    return G(D/2-1)**3/G(3*D/2-3)

for D in [3.9, 3.6, 3.2, 3.05]:
    m, se = DI_mc(D)
    e = DI_exact(D)
    print("D=%.2f  MC=%.6f ± %.6f  exact=%.6f  ratio=%.5f ± %.5f" % (D, m, se, e, m/e, se/e))
