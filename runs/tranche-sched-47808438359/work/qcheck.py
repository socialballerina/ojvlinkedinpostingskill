"""Validate a library queue order against the batch-library rotation rules.

Usage: python3 qcheck.py <order.txt> [start YYYY-MM-DD]
order.txt: one post id per line, in publishing order. Reads front matter from library/.
"""
import re, sys, datetime, os

LIB = os.path.join(os.path.dirname(__file__), '../../../.claude/skills/ojv-linkedin/library')
PLACES = set()  # countries/regions are not entities


def meta(pid):
    s = open(os.path.join(LIB, pid + '.md')).read()
    fm = dict(re.findall(r'^(\w+):\s*(.*)$', s.split('---')[1], re.M))
    ents = [e.strip() for e in fm.get('entities', '').split(';')
            if e.strip() and e.strip().lower() != 'none']
    return dict(arch=fm['archetype'], cta=fm['cta_tier'], hook=fm['hook_pattern'],
                ents=ents, exp=fm.get('expires', 'none'), status=fm.get('status'))


NOT_ENTITIES = {'India', 'Japan', 'China', 'Korea', 'UK', 'Europe', 'APAC', 'Hungary',
                'China industrial robotics', 'industrial robots', 'United States', 'US'}


def violations(seq, M):
    v = []
    for i in range(len(seq)):
        w5 = seq[max(0, i - 4):i + 1]
        if sum(M[p]['arch'] == M[seq[i]]['arch'] for p in w5) > 2:
            v.append((i + 1, 'archetype >2 in 5'))
        w6 = seq[max(0, i - 5):i]
        if any(M[p]['hook'] == M[seq[i]]['hook'] for p in w6):
            v.append((i + 1, 'hook repeat in 6'))
        w20 = seq[max(0, i - 19):i]
        for e in M[seq[i]]['ents']:
            if e in NOT_ENTITIES:
                continue
            if any(e in M[p]['ents'] for p in w20):
                v.append((i + 1, 'entity %s in 20' % e))
        if M[seq[i]]['cta'] == 'hard' and any(M[p]['cta'] == 'hard' for p in w5[:-1]):
            v.append((i + 1, 'hard CTA within 5'))
    from collections import Counter
    c = Counter(e for p in seq for e in M[p]['ents'] if e not in NOT_ENTITIES)
    for e, n in c.items():
        if n > 3:
            v.append((0, 'entity %s used %d times' % (e, n)))
    return v


def expiry(seq, M, start):
    # three a week, Mon/Wed/Fri from start
    d = start
    out = []
    days = []
    while len(days) < len(seq):
        if d.weekday() in (0, 2, 4):
            days.append(d)
        d += datetime.timedelta(days=1)
    for i, p in enumerate(seq):
        e = M[p]['exp']
        if re.match(r'\d{4}-\d{2}-\d{2}$', e) and days[i] > datetime.date.fromisoformat(e):
            out.append((i + 1, p, str(days[i]), e))
    return out, days


if __name__ == '__main__':
    seq = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    start = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.date(2026, 12, 9)
    M = {p: meta(p) for p in seq}
    print('violations:', violations(seq, M))
    ex, days = expiry(seq, M, start)
    print('expiry misses:', ex)
    print('last publish date:', days[-1])
