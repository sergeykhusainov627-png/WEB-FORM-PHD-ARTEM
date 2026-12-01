import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')

print('=== процедуры с <= 2 вхождений (мёртвые) ===')
for i, l in enumerate(lines):
    m = re.match(r'^\s*(Sub|Function)\s+(\w+)', l)
    if m:
        name = m.group(2)
        cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
        if cnt <= 2:
            print('  %-38s стр.%d вхождений %d' % (name, i + 1, cnt))

print()
print('=== модульные Var (первые 300 строк) с <=1 вхождением ===')
for i, l in enumerate(lines[:300], 1):
    m = re.match(r'^\s*(\w+)\s*:\s*[\w\.]+;\s*$', l)
    if m:
        name = m.group(1)
        cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
        if cnt <= 1:
            print('  %-30s стр.%d вхождений %d' % (name, i, cnt))

print()
print('=== Const с <=1 вхождением ===')
for i, l in enumerate(lines, 1):
    m = re.match(r'^\s*Const\s+(\w+)\s*=', l)
    if m:
        name = m.group(1)
        cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
        if cnt <= 1:
            print('  %-30s стр.%d' % (name, i))
