import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read()
lines = t.split('\n')

print('=== 1. DebugText ===')
for i, l in enumerate(lines, 1):
    if 'DebugText' in l:
        print('%5d | %s' % (i, l.strip()[:130]))

print()
print('=== 2. процедуры и число вхождений ===')
procs = []
for i, l in enumerate(lines):
    m = re.match(r'^\s*(Sub|Function)\s+(\w+)', l)
    if m:
        procs.append((i + 1, m.group(1), m.group(2)))

for lineno, kind, name in procs:
    cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
    if cnt <= 1:
        print('  [МЁРТВАЯ] %-34s (объявление на %d, вхождений %d)' % (name, lineno, cnt))

print()
print('=== 3. модульные Var/Const с 1 вхождением ===')
for i, l in enumerate(lines, 1):
    m = re.match(r'^\s*(\w+)\s*:\s*[\w\.]+;', l)
    if m and i < 500:
        name = m.group(1)
        cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
        if cnt <= 1:
            print('  [Var?] %-30s вхождений %d' % (name, cnt))
    m2 = re.match(r'^\s*Const\s+(\w+)\s*=', l)
    if m2:
        name = m2.group(1)
        cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
        if cnt <= 1:
            print('  [Const?] %-30s вхождений %d' % (name, cnt))

print()
print('=== 4. подозрительные символы: подробно ===')
for sym in ('analyticSetArray', '_codeIds', '_sqlNames', '_analyticNames', '_sqlExtraCaptions',
            '_sqlExtraNames', 'EXTRA_NAMES', 'extraPeriods', '_lastError', 'fieldIdByControl',
            'C_NAME_FIELDS', '_sqlTech', 'C_PARAM_P_TECH'):
    cnt = len(re.findall(r'\b' + re.escape(sym) + r'\b', t))
    print('  %-24s %d' % (sym, cnt))
