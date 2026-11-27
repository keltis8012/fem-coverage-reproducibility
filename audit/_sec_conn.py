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


def md(path, a=None, b=None):
    L = open(path, encoding='utf-8').read().split('\n')
    L = L[a - 1:b - 1] if a else L
    return ' '.join(l.strip() for l in L if l.strip() and not l.strip().startswith(('#', '|', '>', '*Table')))


cases = {
    'draft S2 (Problem setting)': ('D:/Paper/FEM/05_manuscript/paper_draft.md', 43, 92),
    'draft S3 (Protocol)': ('D:/Paper/FEM/05_manuscript/paper_draft.md', 95, 120),
    'draft S4 (old Results)': ('D:/Paper/FEM/05_manuscript/paper_draft.md', 123, 221),
    'parts S4 (new Results)': ('D:/Paper/FEM/05_manuscript/parts/results_fixed.md', None, None),
}
for k, (p, a, b) in cases.items():
    t = md(p, a, b)
    S = sent(t)
    f = sum(1 for s in S if s.lower().lstrip('*_ ') .startswith(CONN))
    print(f'{k:28s} words={len(W.findall(t)):5d} sentences={len(S):3d} conn={f:2d} share={100*f/len(S):4.1f}%')
