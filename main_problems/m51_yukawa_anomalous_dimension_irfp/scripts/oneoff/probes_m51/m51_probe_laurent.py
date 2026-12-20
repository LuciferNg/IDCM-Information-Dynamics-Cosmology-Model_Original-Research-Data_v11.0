import mpmath as mp
mp.mp.dps = 60
def f(nu1,nu2,nu3,eps):
    S=nu1+nu2+nu3; D2=2-eps
    num=mp.gamma(D2-nu1)*mp.gamma(D2-nu2)*mp.gamma(D2-nu3)*mp.gamma(S-(4-2*eps))
    den=mp.gamma(nu1)*mp.gamma(nu2)*mp.gamma(nu3)*mp.gamma(3*D2-S)
    return num/den
for tup in [(1,1,1),(1,2,1),(1,1,3),(1,1,4)]:
    # Richardson: fit eps^2 f = c2 + c1 eps + c0 eps^2 over tiny eps with 6 points, solve by LSQ
    pts=[mp.mpf(2)**(-k) for k in range(8,14)]
    g=[e**2*f(*tup,e) for e in pts]
    A=mp.matrix([[1,e,e**2] for e in pts]); b=mp.matrix(g)
    # least squares via normal equations
    At=A.T; N=At*A; rhs=At*b
    sol=mp.lu_solve(N,rhs)
    print(tup, "c2=",mp.nstr(sol[0],12), "c1=",mp.nstr(sol[1],12), "c0=",mp.nstr(sol[2],14))
print("M53 candidate:", mp.nstr(-mp.mpf(9)/2-mp.euler**2+mp.pi**2/12+3*mp.euler,14))
print("old candidate:", mp.nstr(-mp.mpf(9)/2-5*mp.pi**2/24-11*mp.euler**2/4+15*mp.euler/2,14))
