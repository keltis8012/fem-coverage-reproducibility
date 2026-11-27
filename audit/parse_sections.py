"""Parse section structure of the three benchmark papers (plain-text dumps)."""
import re, sys, json

FILES = {
    '118526_pfm_benchmark': r'D:/Paper/FEM/data-fem/_dump_118526.txt',
    '118159_femu_vfm':      r'D:/Paper/FEM/data-fem/_dump_118159.txt',
    '118449_nine_circles':  r'D:/Paper/FEM/data-fem/_dump_118449.txt',
}
STOP = re.compile(r'^(references|bibliography|acknowledg|appendix)', re.I)


def load(p):
    return open(p, 'rb').read().decode('utf-8', 'ignore').replace('\r', '').split('\n')


def is_heading(lines, i):
    s = lines[i].strip()
    if not re.fullmatch(r'\d{1,2}(\.\d{1,2}){0,2}\.?', s):
        return None
    # next non-empty line must be a plausible title
    for j in range(i + 1, min(i + 4, len(lines))):
        nxt = lines[j].strip()
        if not nxt:
            continue
        if len(nxt) > 95 or len(nxt.split()) > 12:
            return None
        if not re.search(r'[A-Za-z]{3}', nxt):
            return None
        if re.match(r'^[a-z]', nxt):          # titles are capitalised or ALL CAPS
            return None
        if re.fullmatch(r'[\d\.\s]+', nxt):
            return None
        return s.rstrip('.'), nxt
    return None


def body_end(lines):
    for i, l in enumerate(lines):
        if STOP.match(l.strip()) and i > len(lines) * 0.5:
            return i
    return len(lines)


def words(s):
    return len(re.findall(r"[A-Za-z][A-Za-z'\-]*", s))


out = {}
for key, path in FILES.items():
    lines = load(path)
    end = body_end(lines)
    heads = []
    for i in range(end):
        h = is_heading(lines, i)
        if h:
            # de-duplicate consecutive false positives on figure axes
            if heads and i - heads[-1][0] < 5:
                continue
            heads.append((i,) + h)
    # section spans
    secs = []
    for k, (i, num, title) in enumerate(heads):
        j = heads[k + 1][0] if k + 1 < len(heads) else end
        txt = ' '.join(lines[i + 2:j])
        secs.append(dict(num=num, title=title, start=i + 1, end=j, words=words(txt),
                         depth=num.count('.') + 1))
    out[key] = dict(total_lines=len(lines), body_end_line=end + 1,
                    body_words=words(' '.join(lines[:end])), sections=secs)

for key, d in out.items():
    print('=' * 80)
    print(key, 'body_words=', d['body_words'], 'body_end_line=', d['body_end_line'])
    for s in d['sections']:
        print(f"  {'  '*(s['depth']-1)}{s['num']} {s['title'][:60]:62s} L{s['start']:5d}-{s['end']:5d} {s['words']:6d}w")
json.dump(out, open(r'D:/Paper/FEM/05_manuscript/audit/_sections.json', 'w'), indent=1)
