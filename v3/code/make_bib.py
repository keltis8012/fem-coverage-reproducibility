
r"""Build the v3 bibliography from the verified reference library.

- scans manuscript.tex for \cite{...} keys
- selects those entries from audit_v3/benchmark/bibitems2.json
- writes v3/manuscript_bib.tex containing the thebibliography block
- reports cited-but-missing and available-but-uncited keys
"""
import io, json, os, re, sys

V3 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIB = os.path.join(V3, 'audit', 'benchmark', 'bibitems2.json')
if not os.path.exists(BIB):
    BIB = os.path.join(os.path.dirname(V3), 'audit_v3', 'benchmark', 'bibitems2.json')


def urlify(line):
    """Wrap bare URLs in \\url{} so that underscores and percent signs are safe."""
    def rep(m):
        url = m.group(0)
        tail = ''
        while url and url[-1] in '.,;':
            tail = url[-1] + tail
            url = url[:-1]
        return r'\url{' + url + '}' + tail
    return re.sub(r'https?://[^\s]+', rep, line)


def main():
    tex = io.open(os.path.join(V3, 'manuscript.tex'), encoding='utf-8').read()
    # strip any existing bibliography block
    body = re.sub(r'\\begin\{thebibliography\}[\s\S]*?\\end\{thebibliography\}', '', tex)
    keys = []
    for m in re.finditer(r'\\cite\{([^}]*)\}', body):
        for k in m.group(1).split(','):
            k = k.strip()
            if k and k not in keys:
                keys.append(k)
    entries = {e['key']: e['line'] for e in json.load(io.open(BIB, encoding='utf-8'))}
    missing = [k for k in keys if k not in entries]
    used = [k for k in keys if k in entries]
    uncited = [k for k in entries if k not in keys]
    out = ['\\begin{thebibliography}{99}']
    for k in used:
        out.append(urlify(entries[k].strip()))
    out.append('\\end{thebibliography}')
    io.open(os.path.join(V3, 'manuscript_bib.tex'), 'w', encoding='utf-8').write('\n\n'.join(out) + '\n')
    io.open(os.path.join(V3, 'audit_bib_keys.txt'), 'w', encoding='utf-8').write(
        'CITED %d\nUSED %d\nUNCITED %d\nMISSING: %s\nUNCITED: %s\n' % (
            len(keys), len(used), len(uncited), ', '.join(missing), ', '.join(uncited)))
    print('cited', len(keys), 'used', len(used), 'uncited available', len(uncited))
    if missing:
        print('MISSING:', missing)
    print('uncited:', uncited)
    # splice into manuscript: replace existing bib or insert before \end{document}
    newbib = r'\input{manuscript_bib}'
    if r'\input{manuscript_bib}' in tex:
        tex2 = tex
    elif r'\begin{thebibliography}' in tex:
        tex2 = re.sub(r'\\begin\{thebibliography\}[\s\S]*?\\end\{thebibliography\}', lambda m: newbib, tex)
    else:
        tex2 = tex.replace(r'\end{document}', newbib + '\n\n\\end{document}')
    io.open(os.path.join(V3, 'manuscript.tex'), 'w', encoding='utf-8').write(tex2)
    print('manuscript updated to \\input{manuscript_bib}')


if __name__ == '__main__':
    main()
