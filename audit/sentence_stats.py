"""Sentence-level statistics for 3 CMAME benchmark papers + our draft.

Run:  D:/install/anaconda/envs/uqbench/python.exe sentence_stats.py
Metrics per text: sentences, mean length, sd, share >40 words, passive-clause share,
we/our per 1k words, citation markers per 1k words, sentence-initial connective share.

Caveats are printed with the table: the passive detector is a `be + past participle`
regex and therefore counts both real passives and adjectival/stative uses; citation
detection differs by style (numeric brackets vs author-year), so compare within style.
"""
import re, json, statistics as st

TEXTS = {
    '118526 (benchmark)': (r'D:/Paper/FEM/data-fem/_dump_118526.txt', 'dump', 1647),
    '118159 (comparative)': (r'D:/Paper/FEM/data-fem/_dump_118159.txt', 'dump', 2558),
    '118449 (challenge)': (r'D:/Paper/FEM/data-fem/_dump_118449.txt', 'dump', 1572),
    'ours (draft S1-S4)': (r'D:/Paper/FEM/05_manuscript/paper_draft.md', 'md', None),
}

W = re.compile(r"[A-Za-z][A-Za-z'\-]*")
ABBR = re.compile(r'\b(e\.g|i\.e|et al|Fig|Figs|Eq|Eqs|Ref|Refs|vs|cf|approx|resp|No)\.$')
PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being|am)\s+(\w+ed|\w+en|built|made|done|shown|"
                     r"known|found|given|taken|written|drawn|set|put|left|held|kept|sought|brought)\b", re.I)
CONN = ('however', 'moreover', 'therefore', 'thus', 'in contrast', 'by contrast', 'consequently',
        'furthermore', 'nevertheless', 'nonetheless', 'hence', 'accordingly', 'in addition',
        'for example', 'for instance', 'in particular', 'specifically', 'finally', 'first',
        'second', 'third', 'similarly', 'instead', 'still', 'yet', 'overall', 'in sum',
        'taken together', 'as a result', 'on the other hand')


def load(path, kind, end):
    raw = open(path, 'rb').read().decode('utf-8', 'ignore').replace('\r', '')
    lines = raw.split('\n')
    if kind == 'dump':
        lines = lines[:end]
        # keep prose lines only: >=6 word tokens, ignore page numbers / axis jitter
        keep = [l for l in lines if len(W.findall(l)) >= 6]
        txt = ' '.join(keep)
        txt = re.sub(r'\b(Figure|Fig\.|Table)\s*\d+[^.]{0,120}', ' ', txt)   # captions
        txt = re.sub(r'arXiv:\S+', ' ', txt)
    else:
        keep = []
        for l in lines:
            s = l.strip()
            if not s or s.startswith('#') or s.startswith('|') or s.startswith('>'):
                continue
            if s.startswith('*') or s.startswith('- ') or re.match(r'^\*\*', s):
                s = re.sub(r'[*`]', '', s)
            keep.append(s)
        txt = ' '.join(keep)
        txt = re.sub(r'^\s*DOI.*$', ' ', txt)
    txt = re.sub(r'\s+', ' ', txt)
    return txt


def sentences(txt):
    # protect decimals and abbreviations, then split on . ! ?
    t = re.sub(r'(\d)\.(\d)', r'\1<DOT>\2', txt)
    t = re.sub(r'\b([A-Z])\.', r'\1<DOT>', t)          # initials
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z(“"(])', t)
    out = []
    for p in parts:
        p = p.replace('<DOT>', '.').strip()
        if len(W.findall(p)) >= 4:                      # drop headings/fragments
            out.append(p)
    return out


rows = {}
for name, (path, kind, end) in TEXTS.items():
    txt = load(path, kind, end)
    sents = sentences(txt)
    nw = len(W.findall(txt))
    lens = [len(W.findall(s)) for s in sents]
    long40 = sum(1 for x in lens if x > 40) / len(lens)
    npass = sum(1 for s in sents if PASSIVE.search(s))
    first = sum(1 for s in sents if s.lower().lstrip('*_ ').startswith(CONN))
    we = len(re.findall(r'\b(we|our|ours|us)\b', txt, re.I))
    cite_brack = len(re.findall(r'\[\d+(?:[,\-–]\s*\d+)*\]', txt))
    cite_year = len(re.findall(r'\((?:[A-Z][A-Za-z\-]+(?:\s+(?:et\s+al\.?|and|&)\s+[A-Z][A-Za-z\-]+)?'
                              r'(?:,\s*[A-Z][A-Za-z\-]+)?,?\s*\d{4}[a-z]?)', txt))
    cite_etal = len(re.findall(r'[A-Z][A-Za-z\-]+\s+et\s+al\.?\s*\(?\d{4}', txt))
    cites = cite_brack + cite_year + cite_etal
    rows[name] = dict(words=nw, sents=len(sents), mean=st.mean(lens), sd=st.pstdev(lens),
                      long40=100 * long40, passive=100 * npass / len(sents),
                      we=1000 * we / nw, cites=1000 * cites / nw,
                      conn=100 * first / len(sents),
                      cite_style=('numeric' if cite_brack > cite_year else 'author-year'))

hdr = f"{'text':24s}{'words':>7s}{'sents':>7s}{'mean':>7s}{'s.d.':>7s}{'>40w%':>7s}{'pass%':>7s}{'we/1k':>7s}{'cite/1k':>8s}{'conn%':>7s}"
print(hdr); print('-' * len(hdr))
for k, r in rows.items():
    print(f"{k:24s}{r['words']:7d}{r['sents']:7d}{r['mean']:7.1f}{r['sd']:7.1f}"
          f"{r['long40']:7.1f}{r['passive']:7.1f}{r['we']:7.1f}{r['cites']:8.2f}{r['conn']:7.1f}")

print('\ncite style:', {k: v['cite_style'] for k, v in rows.items()})
json.dump(rows, open(r'D:/Paper/FEM/05_manuscript/audit/_sentstats.json', 'w'), indent=1)

# benchmark band for the three papers
import itertools
for m in ['mean', 'sd', 'long40', 'passive', 'we', 'cites', 'conn']:
    vals = [rows[k][m] for k in list(rows)[:3]]
    ours = rows['ours (draft S1-S4)'][m]
    print(f'{m:9s} bench range [{min(vals):6.1f},{max(vals):6.1f}]  ours {ours:6.1f}  '
          f'{"OUT" if not min(vals) <= ours <= max(vals) else "in"}')
