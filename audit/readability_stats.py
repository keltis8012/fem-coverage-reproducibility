"""Readability measurements for paper_v2.md against three CMAME benchmarks.

Run:  D:/install/anaconda/envs/uqbench/python.exe readability_stats.py

Outputs six blocks:
  1. sentence length (mean, s.d., >40w share, <8w share)
  2. paragraph length (words/paragraph) and long-paragraph share
  3. nominalisation density (-tion/-ment/-ness per 1k words)
  4. passive-clause share (be + past participle, same regex as sentence_stats.py
     so the numbers stay comparable to audit/benchmark_comparison.md §3)
  5. clause-nesting proxy (commas, relative pronouns, subordinators per sentence)
  6. first-use definition check for m_eff / kappa / split conformal / coverage /
     propagated

Caveats printed with the tables:
 - benchmark dumps are hard-wrapped plain text without paragraph marks; paragraph
   boundaries are recovered from a short-final-line heuristic (a line shorter than
   95 chars that ends in . ! ? :). Paragraph means for the benchmarks are therefore
   accurate to roughly +/-20%, not to the word.
 - the passive detector counts stative/adjectival uses as passive; the absolute
   level is inflated by 3-5 pp but all four texts are measured the same way.
 - "coverage" and "propagated" are common English words here; the first-use check
   asks only whether a definition is in scope at that point, and reports the
   sentence so the judgement can be checked by eye.
"""
import re, sys, json, statistics as st

OURS = sys.argv[1] if len(sys.argv) > 1 else r'D:/Paper/FEM/05_manuscript/paper_v2.md'
BENCH = [
    ('118526', r'D:/Paper/FEM/data-fem/_dump_118526.txt', 1640),
    ('118159', r'D:/Paper/FEM/data-fem/_dump_118159.txt', 2570),
    ('118449', r'D:/Paper/FEM/data-fem/_dump_118449.txt', 1570),
]

W = re.compile(r"[A-Za-z][A-Za-z'\-]*")
ABBR_END = re.compile(r'\b(e\.g|i\.e|et al|al|Fig|Figs|Eq|Eqs|Ref|Refs|vs|cf|approx|resp|No|Sec|Secs|'
                      r'Tab|Proc|Vol|Ed|Eds|Dr|St|Inc|Ltd|i\.e|e\.g)\.$')
PASSIVE = re.compile(
    r"\b(is|are|was|were|be|been|being|am|is not|are not|was not|were not)\s+"
    r"(\w+(?:ed|en)|built|made|done|shown|known|found|given|taken|written|drawn|set|put|left|held|"
    r"kept|sought|brought|seen|chosen|struck|met|read|run|won|born|borne|got|gotten)\b", re.I)
NOMIN = re.compile(r"\b[A-Za-z][a-z]{3,}(?:tions?|sions?|ments?|ness(?:es)?)\b")
RELP = re.compile(r'\b(which|that|who|whom|whose|where|whereby|whenever)\b', re.I)
SUBORD = re.compile(r'\b(although|though|while|whereas|because|since|unless|if|when|whether|'
                    r'as|after|before|until|once|given that|provided that|so that|such that|in that)\b', re.I)
TERMS = ['m_eff', 'kappa', 'split conformal', 'split-conformal', 'coverage', 'propagated',
         'propagation', 'effective']


# ---------------------------------------------------------------- loading
CAPTIONS = []


def cap(sec, s):
    CAPTIONS.append((sec, re.sub(r'[*`]', '', s).strip()))


def load_ours(path):
    """Return list of (section, paragraph_text) for prose paragraphs."""
    raw = open(path, 'rb').read().decode('utf-8', 'ignore').replace('\r', '')
    paras, buf, sec = [], [], '(front matter)'
    for line in raw.split('\n'):
        s = line.strip()
        m = re.match(r'^(#{1,4})\s+(.*)$', s)
        if m:
            if buf:
                paras.append((sec, ' '.join(buf))); buf = []
            sec = m.group(2).strip()
            continue
        if not s:                                  # blank line ends a paragraph in markdown
            if buf:
                paras.append((sec, ' '.join(buf))); buf = []
            continue
        if s.startswith('|') or s.startswith('---'):   # table rows / rules
            if buf:
                paras.append((sec, ' '.join(buf))); buf = []
            continue
        if re.match(r'^\*{1,2}(Table|Fig\.|Figure)\s*\d', s):   # caption (Table or Figure)
            if buf:
                paras.append((sec, ' '.join(buf))); buf = []
            cap(sec, s)
            continue
        if s.startswith('*Authors') or s.startswith('<'):      # placeholders
            continue
        if re.match(r'^\d+\.\s', s):                           # numbered highlight item
            if buf:
                paras.append((sec, ' '.join(buf))); buf = []
            buf.append(re.sub(r'^\d+\.\s*', '', s))
            paras.append((sec, ' '.join(buf))); buf = []
            continue
        s = re.sub(r'[*`$]', '', s)
        buf.append(s)
    if buf:
        paras.append((sec, ' '.join(buf)))
    # drop bibliography block and numbered reference entries
    out = []
    for sec, p in paras:
        if sec.lower().startswith('references'):
            continue
        if re.match(r'^\[\d+\]', p):
            continue
        if p.startswith('| ') or p.startswith('`'):
            continue
        out.append((sec, p))
    return out


def load_bench(path, end):
    raw = open(path, 'rb').read().decode('utf-8', 'ignore').replace('\r', '')
    lines = [l.rstrip() for l in raw.split('\n')[:end]]
    lines = [l for l in lines if not re.match(r'^\s*(arXiv:\S+|\d+\s*$|corresponding author)', l)]
    paras, cur = [], []
    for l in lines:
        s = l.strip()
        if not s:
            if cur:
                paras.append(' '.join(cur)); cur = []
            continue
        if re.match(r'^(Fig\.?|Figure|Table)\s*\d', s):     # captions
            if cur:
                paras.append(' '.join(cur)); cur = []
            continue
        cur.append(s)
        if len(s) < 95 and re.search(r'[.!?:]$', s):
            paras.append(' '.join(cur)); cur = []
    if cur:
        paras.append(' '.join(cur))
    # keep blocks that look like prose, with a paragraph-like length
    out = []
    for p in paras:
        words = W.findall(p)
        if len(words) < 35:
            continue
        alpha = len(re.findall(r'[A-Za-z]', p)) / max(1, len(p))
        if alpha < 0.72:            # equation / table debris
            continue
        out.append(('body', re.sub(r'\s+', ' ', p)))
    return out


# ---------------------------------------------------------------- sentence split
def split_sentences(txt):
    t = re.sub(r'(\d)\.(\d)', r'\1<DOT>\2', txt)
    t = re.sub(r'\b([A-Z])\.', r'\1<DOT>', t)          # initials
    t = re.sub(r'\b(e\.g|i\.e|et al|Fig|Figs|Eq|Eqs|Ref|Refs|vs|cf|Sec|No|approx|resp)\.',
               lambda m: m.group(0).replace('.', '<DOT>'), t)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z(“"(\[])', t)
    out = []
    for p in parts:
        p = p.replace('<DOT>', '.').strip()
        p = p.strip('*` ')
        if len(W.findall(p)) >= 4:
            out.append(p)
    return out


# ---------------------------------------------------------------- per-text pass
def measure(name, paras):
    txt = ' '.join(p for _, p in paras)
    sents = []
    sent_src = []
    for sec, p in paras:
        for s in split_sentences(p):
            sents.append(s); sent_src.append(sec)
    lens = [len(W.findall(s)) for s in sents]
    nw = len(W.findall(txt))
    plens = [len(W.findall(p)) for _, p in paras]

    nomin = len(NOMIN.findall(txt))
    npass = sum(1 for s in sents if PASSIVE.search(s))
    commas = sum(s.count(',') for s in sents)
    rel = sum(len(RELP.findall(s)) for s in sents)
    sub = sum(len(SUBORD.findall(s)) for s in sents)
    # nesting proxy: subordinate clauses per sentence = (relative pronouns + subordinators)
    nest = (rel + sub) / len(sents)

    row = dict(
        name=name, words=nw, sents=len(sents), paras=len(paras),
        sent_mean=st.mean(lens), sent_sd=st.pstdev(lens),
        pct_gt40=100 * sum(1 for x in lens if x > 40) / len(lens),
        pct_lt8=100 * sum(1 for x in lens if x < 8) / len(lens),
        para_mean=st.mean(plens), para_median=st.median(plens),
        para_sd=st.pstdev(plens),
        pct_para_gt250=100 * sum(1 for x in plens if x > 250) / len(plens),
        nomin_per_k=1000 * nomin / nw,
        passive_pct=100 * npass / len(sents),
        comma_per_sent=commas / len(sents),
        relpron_per_sent=rel / len(sents),
        subord_per_sent=sub / len(sents),
        nest_index=nest,
        pct_sent_gt2rel=100 * sum(1 for s in sents if len(RELP.findall(s)) >= 2) / len(sents),
    )
    return row, sents, sent_src, paras


# ---------------------------------------------------------------- first-use check
def first_use(paras, term):
    """Return (char_index, sentence) of the first occurrence of `term`."""
    flat, marks, off = [], [], 0
    for i, (sec, p) in enumerate(paras):
        marks.append((off, i, sec))
        off += len(p) + 1
        flat.extend([p, ' '])
    text = ''.join(flat)
    low = text.lower()
    pos = low.find(term.lower())
    if pos < 0:
        return None, None, None
    # locate enclosing sentence
    s_start = max(text.rfind('. ', 0, pos), text.rfind('.\n', 0, pos)) + 1
    s_end = text.find('. ', pos)
    s_end = len(text) if s_end < 0 else s_end + 1
    sent = text[s_start:s_end].strip()
    sec = None
    for m, i, s in marks:
        if m <= pos:
            sec = (s, i)
    return pos, sent, sec


DEF_CUES = [
    'we write', 'we define', 'is defined', 'defined as', 'where', 'denote', 'is the',
    'denotes', 'read off', 'we call', 'that is,', 'i.e.', 'in the sense', 'refers to',
    'means', 'is a', 'is an', 'namely',
]


def defined_before(paras, term):
    pos, sent, sec = first_use(paras, term)
    if pos is None:
        return dict(term=term, found=False)
    window = ''
    # previous paragraph text (the place where a definition would live)
    flat = []
    for _, p in paras:
        flat.append(p)
    text = ' '.join(flat)
    window = text[max(0, pos - 900):pos + len(sent) if sent else pos + 400]
    local = sent or ''
    cues = [c for c in DEF_CUES if c in local.lower() or c in window.lower()]
    return dict(term=term, found=True, pos=pos, section=(sec[0] if sec else None),
                para_index=(sec[1] if sec else None), sentence=sent[:400],
                cues=cues, defined_in_sentence=any(c in local.lower() for c in DEF_CUES))


# ---------------------------------------------------------------- run
rows = []
store = {}
for name, path, end in BENCH:
    r, sents, src, paras = measure(name, load_bench(path, end))
    rows.append(r); store[name] = (sents, paras)
r, sents, src, paras = measure('ours (v2)', load_ours(OURS))
rows.append(r); store['ours (v2)'] = (sents, paras)

hdr = (f"{'text':11s}{'words':>7s}{'sents':>6s}{'mean':>6s}{'s.d.':>6s}{'>40w%':>6s}{'<8w%':>6s}"
       f"{'para':>6s}{'med':>5s}{'nom/1k':>7s}{'pass%':>6s}{'comma':>6s}{'relp':>5s}"
       f"{'sub':>5s}{'nest':>6s}")
print('# 1-5. Sentence / paragraph / lexical density / passive / nesting')
print(hdr); print('-' * len(hdr))
for x in rows:
    print(f"{x['name']:11s}{x['words']:7d}{x['sents']:6d}{x['sent_mean']:6.1f}{x['sent_sd']:6.1f}"
          f"{x['pct_gt40']:6.1f}{x['pct_lt8']:6.1f}{x['para_mean']:6.0f}{x['para_median']:5.0f}"
          f"{x['nomin_per_k']:7.1f}{x['passive_pct']:6.1f}{x['comma_per_sent']:6.2f}"
          f"{x['relpron_per_sent']:5.2f}{x['subord_per_sent']:5.2f}{x['nest_index']:6.2f}")

print('\n# benchmark band vs ours (OUT = outside the 3-paper min-max)')
for m in ['sent_mean', 'sent_sd', 'pct_gt40', 'pct_lt8', 'para_mean', 'nomin_per_k',
          'passive_pct', 'comma_per_sent', 'nest_index', 'pct_sent_gt2rel']:
    vals = [x[m] for x in rows[:3]]
    ours = rows[3][m]
    lo, hi = min(vals), max(vals)
    dev = (ours - st.mean(vals)) / st.mean(vals) * 100 if st.mean(vals) else 0
    print(f"{m:16s} band [{lo:7.2f},{hi:7.2f}]  ours {ours:7.2f}  dev {dev:+6.1f}%  "
          f"{'OUT' if not lo <= ours <= hi else 'in'}")

# ---------------------------------------------------------------- term first use
print('\n# 6. First-use definition check (ours only)')
ours_paras = store['ours (v2)'][1]
term_res = []
for t in ['m_eff', 'kappa', 'split conformal', 'coverage', 'propagated']:
    d = defined_before(ours_paras, t)
    term_res.append(d)
    if not d['found']:
        print(f"- {t}: NOT FOUND"); continue
    sec = d['section'] or '?'
    print(f"- {t}: first use in §{sec} (para {d['para_index']}), "
          f"definition cue in same sentence: {d['defined_in_sentence']}, cues seen: {d['cues'][:4]}")
    print(f"    > {d['sentence']}")

# ---------------------------------------------------------------- section boundaries
print('\n# 7. Section boundaries: last sentence of section n, first of n+1')
secs = []
cur = None
for (sec, p) in ours_paras:
    if sec != cur:
        secs.append([sec, []]); cur = sec
    secs[-1][1].append(p)
for i in range(len(secs) - 1):
    name_a, ps_a = secs[i]
    name_b, ps_b = secs[i + 1]
    sa = split_sentences(ps_a[-1])
    sb = split_sentences(ps_b[0])
    if not sa or not sb:
        continue
    print(f"\n[{name_a}] -> [{name_b}]")
    print(f"  last : {sa[-1][:260]}")
    print(f"  first: {sb[0][:260]}")

# ---------------------------------------------------------------- hardest paragraphs
print('\n# 8. Paragraph ranking by difficulty (ours)')
scored = []
for i, (sec, p) in enumerate(ours_paras):
    ss = split_sentences(p)
    if not ss:
        continue
    lens = [len(W.findall(s)) for s in ss]
    nom = len(NOMIN.findall(p))
    rel = sum(len(RELP.findall(s)) for s in ss)
    score = (max(lens) / 20.0) + (st.mean(lens) / 25.0) + (nom / max(1, len(W.findall(p)) / 100.0)) \
            + rel / 2.0 + (len(ss) if len(ss) > 5 else 0)
    scored.append((score, i, sec, len(W.findall(p)), len(ss), max(lens), nom, rel, ss[0]))
scored.sort(reverse=True)
for s in scored[:12]:
    print(f"  score {s[0]:5.1f} | para {s[1]:2d} | §{s[2]} | {s[3]:3d} w | {s[4]} sent | "
          f"maxlen {s[5]:3d} | nom {s[6]:2d} | rel {s[7]:2d}")
    print(f"      first: {s[8][:150]}")

# ---------------------------------------------------------------- short / long sentences
print('\n# 9. Sentences shorter than 8 words (ours) - drives the <8w% deviation')
short = [s for s in sents if len(W.findall(s)) < 8]
for s in short:
    print(f"  [{len(W.findall(s))}w] {s[:140]}")
print(f'  total {len(short)} of {len(sents)}')

print('\n# 10. Longest sentences (ours), top 12')
pairs = sorted(((len(W.findall(s)), s) for s in sents), reverse=True)[:12]
for n, s in pairs:
    print(f"  [{n}w] {s[:180]}")

print('\n# 11. Per-section prose weight (ours)')
sec_w, sec_n, sec_s = {}, {}, {}
for (sec, p), n in zip(ours_paras, [len(W.findall(p)) for _, p in ours_paras]):
    sec_w[sec] = sec_w.get(sec, 0) + n
    sec_n[sec] = sec_n.get(sec, 0) + 1
for sec, p in ours_paras:
    sec_s[sec] = sec_s.get(sec, 0) + len(split_sentences(p))
for sec in sec_w:
    print(f"  {sec[:58]:60s} {sec_w[sec]:5d} w  {sec_n[sec]:2d} para  "
          f"{sec_w[sec]/max(1,sec_n[sec]):5.0f} w/para  {sec_w[sec]/max(1,sec_s[sec]):5.1f} w/sent")

json.dump(dict(rows=rows, terms=[{k: v for k, v in d.items() if k != 'sentence'} for d in term_res]),
          open(r'D:/Paper/FEM/05_manuscript/audit/_readability.json', 'w'), indent=1)
print('\nwrote audit/_readability.json')

# ---------------------------------------------------------------- captions
print('\n# 12. Captions found (ours)')
for sec, c in CAPTIONS:
    print(f"[{sec[:30]}] {c}")
print(f'  {len(CAPTIONS)} captions')
