import csv, re, datetime, sys, glob
sys.setrecursionlimit(10000)
LIB='.'
old=[r['post_id'] for r in csv.DictReader(open('QUEUE.csv'))]
new=['OJV-L%03d'%n for n in range(41,51)]
ids=old+new
NOTENT={'india','japan','hungary','korea','china','europe','spain','china industrial robotics','china biotech out-licensing','none',''}
meta={}
for pid in ids:
    s=open(pid+'.md').read().split('---')[1]
    d={}
    for line in s.strip().split('\n'):
        if ':' in line:
            k,v=line.split(':',1); d[k.strip()]=v.strip()
    ents={e.strip().lower() for e in d.get('entities','').split(';')} - NOTENT
    exp=d.get('expires','none')
    try: exp=datetime.date.fromisoformat(exp[:10])
    except: exp=None
    meta[pid]=dict(arch=d['archetype'],hook=d['hook_pattern'],cta=d['cta_tier'],ents=ents,exp=exp)
start=datetime.date(2026,11,30)
def pubdate(pos): return start+datetime.timedelta(days=(pos-1)*7/3)
N=len(ids)
def deadline(pid):
    e=meta[pid]['exp']
    if not e: return N+1
    p=1
    while p<=N and pubdate(p)<e: p+=1
    return p-1
oldpos={pid:i for i,pid in enumerate(old)}
def key(pid):
    # prefer existing order; new posts slot by deadline
    return (deadline(pid), oldpos.get(pid, 100))
def ok(seq,pid):
    m=meta[pid]; i=len(seq)
    last4=seq[-4:]
    if sum(meta[x]['arch']==m['arch'] for x in last4)>=2: return False
    if any(meta[x]['hook']==m['hook'] for x in seq[-5:]): return False
    for x in seq[-19:]:
        if meta[x]['ents'] & m['ents']: return False
    if m['cta']=='hard' and any(meta[x]['cta']=='hard' for x in seq[-4:]): return False
    if deadline(pid) < i+1: return False
    return True
best=None
def dfs(seq,rem):
    global best
    if not rem: best=list(seq); return True
    # any remaining post whose deadline is now must go
    pos=len(seq)+1
    for pid in rem:
        if deadline(pid)<pos: return False
    order=sorted(rem,key=lambda p:(min(deadline(p),N+1)-pos>3, oldpos.get(p, 1000) if p in oldpos else 0, deadline(p)))
    # stable: existing posts in old order; new ones interleaved
    order=sorted(rem,key=lambda p:(0 if deadline(p)-pos<=2 else 1, rank[p]))
    for pid in order:
        if ok(seq,pid):
            seq.append(pid); rem.remove(pid)
            if dfs(seq,rem): return True
            rem.add(pid); seq.pop()
    return False
# desired rank: existing order, with new posts given target ranks
target={'OJV-L043':18.5,'OJV-L042':22.5,'OJV-L041':27.5,'OJV-L048':33.5,'OJV-L044':37.5,'OJV-L050':40.5,'OJV-L046':41.5,'OJV-L045':43.5,'OJV-L047':45.5,'OJV-L049':47.5}
rank={p:oldpos[p] for p in old}; rank.update(target)
ok_=dfs([],set(ids))
print('found',ok_)
for i,p in enumerate(best,1):
    m=meta[p]; print(i,p,m['arch'],m['cta'],m['hook'],m['exp'],pubdate(i),'dl',deadline(p),sorted(m['ents']))
open('../work/order.txt','w').write('\n'.join(best))
