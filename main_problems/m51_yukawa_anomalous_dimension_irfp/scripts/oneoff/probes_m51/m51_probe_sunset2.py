import numpy as np
from scipy.special import gamma as G

def numeric_sunset(D, N=800):
    a = -3*D/2 + 3
    b = D - 3
    x, w = np.polynomial.legendre.leggauss(N)
    u = 0.5*(x+1); wu = 0.5*w          # [0,1]
    v = u.copy(); wv = wu.copy()
    U, V = np.meshgrid(u, v, indexing='ij')
    Wq = np.outer(wu, wv)
    s = U**4
    t = V**2
    wq = s*s*t*(1-t) + (1-s)*s
    zxy = (1-s)*s*t*(1-t)
    f = (wq**a)*(zxy**b)*s*(4*U**3)*(2*V)
    val = np.sum(f*Wq)
    return np.pi**D * G(3-D) * val

def analytic(D):
    return (4*np.pi)**(-D) * G(3-D) * (G(D/2-1)**3) / G(3*D/2-3)

for D in [3.9, 3.5, 3.0, 2.5]:
    n = numeric_sunset(D); a = analytic(D)
    print("D=%.2f  numeric=%+.10e  analytic=%+.10e  ratio=%.10f" % (D, n, a, n/a))
