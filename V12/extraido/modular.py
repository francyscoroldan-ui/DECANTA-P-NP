"""Finite-module syndrome size and count. Optional SymPy, no factoring q.
SNF exact; no unproved runtime bound for this implementation.
"""
from math import gcd,prod
from sympy import Matrix,ZZ
from sympy.matrices.normalforms import smith_normal_form

def image_size(H,q):
    if q<2:raise ValueError('q')
    if not H or not H[0]:return 1
    D=smith_normal_form(Matrix(H),domain=ZZ)
    return prod(q//gcd(int(D[i,i]),q) for i in range(min(D.shape)))
def analyze(H,b,q,cut,n=None):
    if n is None:n=len(H[0]) if H else 0
    if len(H)!=len(b) or any(len(r)!=n for r in H) or not 0<=cut<=n:raise ValueError('shape')
    size=image_size(H,q);compat=image_size([r+[v] for r,v in zip(H,b)],q)==size
    return dict(compatible=compat,count=q**n//size if compat else 0,width=image_size([r[:cut] for r in H],q)*image_size([r[cut:] for r in H],q)//size if compat else 0)
