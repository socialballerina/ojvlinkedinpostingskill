import csv, datetime
old=[r['post_id'] for r in csv.DictReader(open('QUEUE.csv'))]
new=['OJV-L%03d'%n for n in range(41,51)]
NOTENT={'india','japan','hungary','korea','china','europe','spain','china industrial robotics','china biotech out-licensing','none',''}
meta={}
for pid in old+new:
    s=open(pid+'.md').read().split('---')[1]; d={}
    for line in s.strip().split('\n'):
        if ':' in line: k,v=line.split(':',1); d[k.strip()]=v.strip()
    ents={e.strip().lower() for e in d.get('entities','').split(';')}-NOTENT
    try: exp=datetime.date.fromisoformat(d.get('expires','')[:10])
    except: exp=None
    meta[pid]=dict(arch=d['archetype'],hook=d['hook_pattern'],cta=d['cta_tier'],ents=ents,exp=exp)
start=datetime.date(2026,11,30)
pub=lambda pos: start+datetime.timedelta(days=(pos-1)*7/3)
def violations(seq):
    v=[]
    for i,p in enumerate(seq):
        m=meta[p]
        w=seq[max(0,i-4):i+1]
        if sum(meta[x]['arch']==m['arch'] for x in w)>2: v.append((i+1,'arch5'))
        if any(meta[x]['hook']==m['hook'] for x in seq[max(0,i-5):i]): v.append((i+1,'hook6',p))
        for x in seq[max(0,i-19):i]:
            if meta[x]['ents']&m['ents']: v.append((i+1,'ent20',p,x,meta[x]['ents']&m['ents']))
        if m['cta']=='hard' and any(meta[x]['cta']=='hard' for x in seq[max(0,i-4):i]): v.append((i+1,'hard5'))
        if m['exp'] and pub(i+1)>=m['exp']: v.append((i+1,'expired',p))
    return v
if __name__=='__main__':
    print('old violations',violations(old))
    target={'OJV-L043':19,'OJV-L042':23,'OJV-L041':28,'OJV-L048':34,'OJV-L044':38,'OJV-L046':41,'OJV-L050':43,'OJV-L045':45,'OJV-L047':47,'OJV-L049':49}
    seq=list(old)
    for p in sorted(target,key=lambda p:target[p]):
        cands=[]
        for pos in range(len(seq)+1):
            s=seq[:pos]+[p]+seq[pos:]
            # only judge violations up to placed items
            cands.append((len(violations(s)),abs(pos+1-target[p]),pos))
        cands.sort(); seq.insert(cands[0][2],p)
    print('final violations',violations(seq))
    for i,p in enumerate(seq,1):
        m=meta[p]; print(i,p,m['arch'],m['cta'],m['hook'],m['exp'],pub(i))
    open('../work/order.txt','w').write('\n'.join(seq))
