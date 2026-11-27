from pathlib import Path
import re

BASE = Path(r'D:\Paper\FEM\05_manuscript')
idp = BASE / 'parts' / 'intro_discussion.md'
bt = BASE / 'Latex' / 'build_tex.py'

s = idp.read_text(encoding='utf-8')
s = s.replace('winner’s-curse', "winner's-curse").replace('Lipschitz–Killing', 'Lipschitz-Killing')
idp.write_text(s, encoding='utf-8')
appendix = s.split('# Appendix B.')[1].split('# Data and code availability')[0]
spans = sorted(set(re.findall(r'`([^`]+)`', appendix)), key=len, reverse=True)


def to_latex(text):
    t = text
    t = t.replace('ceil(', r'\lceil(')
    t = t.replace('ŷ_j*', r'\hat{y}_{j^*}').replace('ŷ_j', r'\hat{y}_j').replace('ŷ', r'\hat{y}')
    t = t.replace('Δ_j*', r'\Delta_{j^*}').replace('Δ_j', r'\Delta_j').replace('Δ(s)', r'\Delta(s)')
    t = t.replace('α_Q', r'\alpha_Q').replace('α*', r'\alpha^*').replace('α', r'\alpha')
    t = t.replace('κ0', r'\kappa_0').replace('κ', r'\kappa')
    t = t.replace('ε', r'\varepsilon').replace('δ', r'\delta').replace('±', r'\pm').replace('∞', r'\infty')
    t = t.replace('→', r'\to').replace('≤', r'\le').replace('≥', r'\ge')
    t = t.replace('argmax_j', r'\arg\max_j').replace('max_j', r'\max_j').replace('sup_s', r'\sup_s')
    t = t.replace('m_eff', r'm_{\mathrm{eff}}')
    t = t.replace('q_S(J)', r'q_{S(J)}').replace('q_S(j)', r'q_{S(j)}')
    t = t.replace('e_i,j', r'e_{i,j}')
    t = t.replace('j*', r'j^*')
    t = re.sub(r'\\lceil\(\((.*?)\)\)', r'\\lceil(\1)\\rceil', t)
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.replace(' ,', ',').replace(' )', ')')
    return '$' + t + '$'


src = bt.read_text(encoding='utf-8')
lines = []
for span in spans:
    if len(span) == 1 and span.isalpha():
        continue
    entry = '    (%s, %s),' % (repr(span), repr(to_latex(span)))
    if entry not in src:
        lines.append(entry)

needle = 'OVERRIDES = [\n'
assert src.count(needle) == 1
if lines:
    src = src.replace(needle, needle + '\n'.join(lines) + '\n', 1)

# unicode punctuation fallback rules
needle2 = "    (r'α', r'$\\\\alpha$'),"
if needle2 in src:
    src = src.replace(needle2, "    (r'’', \"'\"),\n    (r'–', '-'),\n" + needle2, 1)

bt.write_text(src, encoding='utf-8')
print('inserted', len(lines), 'appendix overrides')
