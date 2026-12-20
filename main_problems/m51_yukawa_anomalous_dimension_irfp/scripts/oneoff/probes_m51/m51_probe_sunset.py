import mpmath as mp
mp.mp.dps = 30

def numeric_sunset(D, p2=1, N=200):
    a = -3*D/2 + 3
    b = D - 3
    # (s,t) -> (u,v): s = u^4, t = v^2  (removes s^{-0.75} and t^{±0.5})
    def f(u, v):
        s = u**4
        t = v**2
        w = s*s*t*(1-t) + (1-s)*s
        zxy = (1-s)*s*t*(1-t)*p2
        dsdu = 4*u**3
        dtdv = 2*v
        return (w**a)*(zxy**b)*s*dsdu*dtdv
    # 2D Gauss-Legendre
    xs, ws = mp.polyroots([(0,)*N + [1]] if False else None) if False else (None, None)
    nodes, weights = [], []
    x, w = mp.quadgl(lambda z: 1, [0, 1], maxdegree=N, error=False) if False else (None, None)
    # 用 mp.quad 之 Gauss-Legendre 節點：改用 tanh-sinh 但已正則化
    val = mp.quad(lambda u: mp.quad(lambda v: f(u, v), [0, 1], method='gauss-legendre', maxdegree=N),
                  [0, 1], method='gauss-legendre', maxdegree=N)
    return mp.pi**D * mp.gamma(3-D) * val

def analytic(D, p2=1):
    return (4*mp.pi)**(-D) * (p2**(D-3)) * mp.gamma(3-D) * (mp.gamma(D/2-1)**3) / mp.gamma(3*D/2-3)

for D in [3.9, 3.5, 3.0]:
    n = numeric_sunset(D)
    a = analytic(D)
    print("D=%.2f  numeric=%.12g  analytic=%.12g  ratio=%.12g" % (D, n, a, n/a))
