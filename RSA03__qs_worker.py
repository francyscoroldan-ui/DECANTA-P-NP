# Internal worker for only synthetic small test cases, no network.
import sys,json
from sympy.ntheory import qs
n,b,m=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
assert n.bit_length()<=160, "Only the small synthetic SIQS benchmark is supported"
a=qs(n,b,m,seed=20261205)
print(json.dumps([int(x) for x in a]))
