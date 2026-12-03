import io, os
TAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tables')
for fn in os.listdir(TAB):
    if not fn.endswith('.tex'):
        continue
    fp = os.path.join(TAB, fn)
    lines = io.open(fp, encoding='utf-8').read().split(chr(10))
    out = []
    n = 0
    for ln in lines:
        st = ln.rstrip()
        if st.endswith(chr(92)) and not st.endswith(chr(92)*2):
            st = st + chr(92)
            n += 1
        out.append(st)
    if n:
        io.open(fp, 'w', encoding='utf-8').write(chr(10).join(out))
print('rows normalised')
