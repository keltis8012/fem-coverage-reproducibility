import re, collections

FILES = ['intro_discussion.md', 'methods_rewritten.md', 'results_fixed.md']
tot_ev = 0
tot_keys = set()
for f in FILES:
    t = open('D:/Paper/FEM/05_manuscript/parts/' + f, encoding='utf-8').read()
    ev = re.findall(r'\{cite:([^}]*)\}', t)
    keys = [k.strip() for grp in ev for k in grp.split(',') if k.strip()]
    ws = len(re.findall(r"[A-Za-z][A-Za-z'\-]*", t))
    tot_ev += len(ev)
    tot_keys |= set(keys)
    print(f'{f:24s} events={len(ev):3d} key_uses={len(keys):3d} distinct={len(set(keys)):3d} '
          f'words={ws:5d} ev/1k={1000*len(ev)/ws:5.2f} ev/100w={100*len(ev)/ws:4.2f}')
print(f'\ntotal events={tot_ev}  distinct keys={len(tot_keys)}')
# repeats
c = collections.Counter()
for f in FILES:
    t = open('D:/Paper/FEM/05_manuscript/parts/' + f, encoding='utf-8').read()
    for grp in re.findall(r'\{cite:([^}]*)\}', t):
        for k in grp.split(','):
            if k.strip():
                c[k.strip()] += 1
print('most reused:', c.most_common(6))
print('used once:', sum(1 for k, v in c.items() if v == 1))
