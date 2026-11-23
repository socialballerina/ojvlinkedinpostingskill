import sys; sys.path.insert(0,'../work')
from order2 import *
import itertools
rest=[p for p in new if p!='OJV-L043']
best=None
for pos in range(20,40):
    base=old[:pos]+['OJV-L043']+old[pos:]
    if violations(base): continue
    def dfs(seq,rem):
        if not rem: return seq
        for p in rem:
            s=seq+[p]
            if not violations(s[-25:]) :
                r=dfs(s,[x for x in rem if x!=p])
                if r: return r
        return None
    # prefer A first then others
    r=dfs(base,sorted(rest,key=lambda p:(meta[p]['arch']!='A',p)))
    if r and not violations(r): best=r; print('L043 at',pos+1); break
for i,p in enumerate(best,1):
    m=meta[p]; print(i,p,m['arch'],m['cta'],m['hook'],m['exp'],pub(i))
print(violations(best))
open('../work/order.txt','w').write('\n'.join(best))
