import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

def show(sym):
    print('=== %s ===' % sym)
    for i, l in enumerate(lines, 1):
        if re.search(r'\b' + re.escape(sym) + r'\b', l):
            print('%5d | %s' % (i, l.strip()[:130]))
    print()

for s in ('analyticSetArray', '_codeIds', 'extraPeriods', '_sqlNames', '_sqlExtraNames', 'EXTRA_NAMES',
          '_analyticNames', '_sqlExtraCaptions', 'selectionsDebugText', 'C_LINK_PARAMS'):
    show(s)

print('=== p_* declarations (module vars) ===')
cnt = 0
for i, l in enumerate(lines, 1):
    if re.match(r'^\s*p_\w+\s*:\s*\w+;', l):
        print('%5d | %s' % (i, l.strip()[:100]))
        cnt += 1
print('всего p_*:', cnt)
print()
print('=== первые 120 строк (Var/Const блок) ===')
for i in range(0, min(120, len(lines))):
    print('%4d | %s' % (i + 1, lines[i].rstrip()[:115]))
