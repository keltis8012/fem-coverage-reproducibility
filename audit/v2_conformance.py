"""Conformance check of assembled paper_v2.md against the three CMAME benchmarks.

Read-only. Usage:
  D:/install/anaconda/envs/uqbench/python.exe audit/v2_conformance.py
"""
import re
import json
import statistics as st

PATH = 'D:/Paper/FEM/05_manuscript/paper_v2.md'
W = re.compile(r"[A-Za-z][A-Za-z'\-]*")
CITE = re.compile(r'\[\d+(?:[,\u2013-]\s*\d+)*\]')
FIGTXT = re.compile(r'(?:Fig\.|Figure)\s*(\d)')
TAB = re.compile(r'^\*Table', re.M)
CONN = ('however', 'moreover', 'therefore', 'thus', 'in contrast', 'by contrast', 'consequently',
        'furthermore', 'nevertheless', 'nonetheless', 'hence', 'accordingly', 'in addition',
        'for example', 'for instance', 'in particular', 'specifically', 'finally', 'first',
        'second', 'third', 'similarly', 'instead', 'while', 'whereas', 'yet', 'still', 'overall',
        'in sum', 'taken together', 'as a result', 'on the other hand')
PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being|am)\s+(\w+ed|\w+en|built|made|done|shown|"
                     r"known|found|given|taken|written|drawn|set|put|left|held|kept|sought|brought)\b",
                     re.I)
WE = re.compile(r'\b(we|our|ours|us)\b', re.I)


def body_of(raw):
    cut = raw.find('## References')
    return raw if cut < 0 else raw[:cut]


def prose(text):
    keep = []
    for line in text.split('\n'):
        s = line.strip()
        if not s or s.startswith('#') or s.startswith('|') or s.startswith('>') or s.startswith('*Table'):
            continue
        if re.match(r'^\*?Figure \d', s) or s.startswith('---'):
            continue
        s = CITE.sub(' ', s)
        keep.append(s)
    return ' '.join(keep)


def sents(t):
    t = re.sub(r'(\d)\.(\d)', r'\1<D>\2', t)
    t = re.sub(r'\b([A-Z])\.', r'\1<D>', t)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z\u201c"(])', t)
    return [p.replace('<D>', '.').strip() for p in parts if len(W.findall(p)) >= 4]


raw = open(PATH, encoding='utf-8').read()
body = body_of(raw)

heads = [(m.start(), m.group(1).strip()) for m in re.finditer(r'^# (.+)$', body, re.M)]
rows, order = {}, []
for i, (pos, title) in enumerate(heads):
    end = heads[i + 1][0] if i + 1 < len(heads) else len(body)
    chunk = body[pos:end]
    p = prose(chunk)
    S = sents(p)
    rows[title] = dict(words=len(W.findall(p)), sents=len(S),
                       mean=st.mean([len(W.findall(x)) for x in S]) if S else 0,
                       conn=sum(1 for x in S if x.lower().startswith(CONN)),
                       cites=len(CITE.findall(chunk)),
                       figs=len(FIGTXT.findall(chunk)),
                       tabs=len(TAB.findall(chunk)))
    order.append(title)

core = [t for t in order if not re.match(r'(abstract|highlights|data and code)', t, re.I)
        and not t.startswith('A controlled measurement')]
body_words = sum(rows[t]['words'] for t in core)

print(f"{'section':44s}{'words':>7s}{'share':>7s}{'sent':>6s}{'mean':>6s}{'conn':>6s}{'cite':>6s}{'fig':>5s}{'tab':>5s}")
for t in order:
    r = rows[t]
    share = 100 * r['words'] / body_words if t in core else 0
    print(f"{t[:44]:44s}{r['words']:7d}{share:6.1f}%{r['sents']:6d}{r['mean']:6.1f}"
          f"{r['conn']:6d}{r['cites']:6d}{r['figs']:5d}{r['tabs']:5d}")

p = prose(body)
S = sents(p)
wc = len(W.findall(p))
lens = [len(W.findall(x)) for x in S]
figs = set(FIGTXT.findall(body))
metrics = dict(
    words=wc, sents=len(S), mean=st.mean(lens), sd=st.pstdev(lens),
    long40=100 * sum(1 for x in lens if x > 40) / len(lens),
    passive=100 * sum(1 for x in S if PASSIVE.search(x)) / len(S),
    we=1000 * len(WE.findall(p)) / wc,
    cites=1000 * len(CITE.findall(body)) / wc,
    conn=100 * sum(1 for x in S if x.lower().startswith(CONN)) / len(S),
    figs=len(figs), tabs=len(TAB.findall(body)),
    words_per_fig=wc / max(1, len(figs)),
)
print('\n--- whole body (S1-S6, refs excluded) ---')
for k, v in metrics.items():
    print(f'  {k:14s} {v:8.2f}' if isinstance(v, float) else f'  {k:14s} {v:8d}')

BENCH = {
    'mean': (25.9, 32.5), 'sd': (12.6, 21.1), 'long40': (9.6, 27.9),
    'passive': (29.5, 32.2), 'we': (4.3, 17.6), 'cites': (3.45, 14.58),
    'conn': (7.6, 12.8),
}
print('\n--- vs benchmark band ---')
for k, (lo, hi) in BENCH.items():
    v = metrics[k]
    print(f'  {k:9s} ours {v:6.2f}  band [{lo},{hi}]  {"OK" if lo <= v <= hi else "OUT"}')

json.dump({'sections': rows, 'body': metrics},
          open('D:/Paper/FEM/05_manuscript/audit/v2_conformance.json', 'w'), indent=1)
