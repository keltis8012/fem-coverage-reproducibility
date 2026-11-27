"""Architecture-level statistics for the three benchmark papers + our draft."""
import re, json

HEADS = {
 '118526': [  # (line_of_number, num, title)
  (37,'1','Introduction'),(144,'2','Methods'),(152,'2.1','Phase Field Model Preliminaries'),
  (154,'2.1.1','Phase Field Modeling of Fracture'),(314,'2.1.2','Energy Decomposition Methods'),
  (402,'2.1.3','Benchmark Validation Problems'),(597,'2.2','Dataset specifications'),
  (709,'2.3','Baseline Models'),(728,'2.3.1','Physics Informed Neural Networks'),
  (769,'2.3.2','Fourier Neural Operator (FNO)'),(788,'2.3.3','UNet'),(802,'2.4','Ensembling methods'),
  (890,'3','Results and Discussion'),(897,'3.1','PINN Baseline'),(1101,'3.2','FNO Baseline'),
  (1378,'3.3','UNet Baseline'),(1389,'3.4','Ensemble approaches'),
  (1525,'3.5','Overall Baseline Model Performance'),(1554,'3.6','A Note on Performance Metrics'),
  (1602,'4','Conclusion'),(1629,'5','Additional Information')],
 '118159': [
  (38,'1','Introduction'),(156,'2','Variational problem'),(414,'3','Inverse formulations'),
  (420,'3.1','FEMU objective function'),(511,'3.2','VFM objective function and gradients'),
  (558,'3.2.1','Forward sensitivity-VFM'),(687,'3.2.2','Adjoint sensitivity-VFM'),
  (933,'4','Numerical comparisons'),(947,'4.1','Assumptions and gradient verification'),
  (1076,'4.2','E1 accuracy and time'),(1286,'4.3','E2 initial inputs'),
  (1405,'4.4','E3 noisy data'),(2040,'4.5','E4 hardening misspecification'),
  (2136,'4.6','E5 mesh density'),(2165,'4.7','E6 plane stress'),
  (2511,'5','Discussion'),(2540,'6','Conclusion')],
 '118449': [
  (30,'1','Introduction'),(213,'2','Nucleation by strength'),(243,'2.1','Uniaxial tension'),
  (461,'2.2','Biaxial tension'),(647,'2.3','Torsion'),(767,'3','Nucleation by Griffith'),
  (806,'3.1','Pure-shear'),(951,'4','Nucleation strength-Griffith mediation'),
  (982,'4.1','Single edge notch'),(1110,'4.2','Indentation'),(1163,'4.3','Poker-chip'),
  (1213,'5','Propagation'),(1245,'5.1','Double cantilever beam'),(1410,'5.2','Trousers'),
  (1522,'6','Final comments')],
}
END = {'118526': 1647, '118159': 2558, '118449': 1572}
PATH = {'118526': r'D:/Paper/FEM/data-fem/_dump_118526.txt',
        '118159': r'D:/Paper/FEM/data-fem/_dump_118159.txt',
        '118449': r'D:/Paper/FEM/data-fem/_dump_118449.txt'}
W = re.compile(r"[A-Za-z][A-Za-z'\-]*")


def load(p):
    return open(p, 'rb').read().decode('utf-8', 'ignore').replace('\r', '').split('\n')


def prose_words(lines):
    """words on lines that look like prose (>=6 word tokens), to skip axis/table jitter"""
    n = 0
    for l in lines:
        toks = W.findall(l)
        if len(toks) >= 6:
            n += len(toks)
    return n


def caption_hits(lines, a, b):
    fig = tab = 0
    for l in lines[a:b]:
        if re.match(r'^\s*(Figure|Fig\.)\s*\d+', l):
            fig += 1
        if re.match(r'^\s*Table\s*\d+', l):
            tab += 1
    return fig, tab


res = {}
for k, heads in HEADS.items():
    lines = load(PATH[k])
    res[k] = []
    for i, (ln, num, title) in enumerate(heads):
        nxt = heads[i + 1][0] if i + 1 < len(heads) else END[k] - 1
        # heading number line may be followed by title line(s); start counting at ln+2
        seg = lines[ln + 1:nxt]
        f, t = caption_hits(lines, ln, nxt)
        res[k].append(dict(num=num, title=title, l0=ln, l1=nxt,
                           words=prose_words(seg), figs=f, tabs=t,
                           depth=num.count('.') + 1))

for k, secs in res.items():
    tot = sum(s['words'] for s in secs)
    print('=' * 90)
    print(f'{k}  prose_words(all sections)={tot}  figs={sum(s["figs"] for s in secs)}  tabs={sum(s["tabs"] for s in secs)}')
    for s in secs:
        print(f"  {'  '*(s['depth']-1)}{s['num']:6s} {s['title'][:52]:54s} L{s['l0']:5d} {s['words']:5d}w {100*s['words']/tot:4.1f}%  F{s['figs']} T{s['tabs']}")

json.dump(res, open(r'D:/Paper/FEM/05_manuscript/audit/_arch.json', 'w'), indent=1)
