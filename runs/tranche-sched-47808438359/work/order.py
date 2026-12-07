import sys; sys.path.insert(0,'.')
from qcheck import meta, violations, expiry
import datetime
old=[l.strip() for l in open('current.txt') if l.strip()]
new=['OJV-L%03d'%i for i in range(51,61)]
M={p:meta(p) for p in old+new}
start=datetime.date(2026,12,9)
def dfs(seq,rem):
    if not rem: return seq
    # prefer earliest expiry first
    for p in sorted(rem,key=lambda p:(M[p]['exp'] if M[p]['exp'][0]=='2' else '9999',p)):
        s=seq+[p]
        if not violations(s[-25:],M) and not expiry(s,M,start)[0]:
            r=dfs(s,[x for x in rem if x!=p])
            if r: return r
    return None
best=dfs(old,new)
print(violations(best,M)); print(expiry(best,M,start)[0])
for i,p in enumerate(best[45:],46): print(i,p,M[p]['arch'],M[p]['cta'],M[p]['hook'],M[p]['exp'],M[p]['ents'])
open('order.txt','w').write('\n'.join(best)+'\n')
