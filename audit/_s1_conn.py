import re
W = re.compile(r"[A-Za-z][A-Za-z'\-]*")
CONN = ('however', 'moreover', 'therefore', 'thus', 'in contrast', 'by contrast', 'consequently',
        'furthermore', 'nevertheless', 'nonetheless', 'hence', 'accordingly', 'in addition',
        'for example', 'for instance', 'in particular', 'specifically', 'finally', 'first',
        'second', 'third', 'similarly', 'instead', 'while', 'whereas', 'yet', 'still', 'overall',
        'in sum', 'taken together', 'as a result', 'on the other hand')


def sent(t):
    t = re.sub(r'(\d)\.(\d)', r'\1<D>\2', t)
    t = re.sub(r'\b([A-Z])\.', r'\1<D>', t)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z(“"(])', t)
    return [p.replace('<D>', '.').strip() for p in parts if len(W.findall(p)) >= 4]


def dump(p, a, b):
    L = open(p, 'rb').read().decode('utf-8', 'ignore').replace('\r', '').split('\n')[a - 1:b - 1]
    return ' '.join(l for l in L if len(W.findall(l)) >= 6)


def md(p, a, b):
    L = open(p, encoding='utf-8').read().split('\n')[a - 1:b - 1]
    return ' '.join(l.strip() for l in L if l.strip() and not l.strip().startswith(('#', '|', '>')))


cases = {
    '118526 S1': dump('D:/Paper/FEM/data-fem/_dump_118526.txt', 37, 110),
    '118159 S1': dump('D:/Paper/FEM/data-fem/_dump_118159.txt', 38, 156),
    '118449 S1': dump('D:/Paper/FEM/data-fem/_dump_118449.txt', 30, 112),
    'ours S1': md('D:/Paper/FEM/05_manuscript/paper_draft.md', 21, 40),
}
for k, t in cases.items():
    S = sent(t)
    f = sum(1 for s in S if s.lower().lstrip('*_ ').startswith(CONN))
    wc = len(W.findall(t))
    print(f'{k:10s} words={wc:5d} sentences={len(S):3d} initial_conn={f:2d} share={100*f/len(S):4.1f}%')
