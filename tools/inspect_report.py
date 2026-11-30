import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
print('строк:', len(lines))
print('=== константы ===')
for i, l in enumerate(lines, 1):
    if re.match(r'^\s*Const\s+', l):
        print('%4d | %s' % (i, l.strip()[:110]))
print()
print('=== formatSheet ===')
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Sub formatSheet', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Sub formatSheet', lines[k]))
for k in range(i, j + 1):
    print('%4d | %s' % (k + 1, lines[k].rstrip()[:115]))
print()
print('=== getParamText ===')
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Function getParamText', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function getParamText', lines[k]))
for k in range(i, j + 1):
    print('%4d | %s' % (k + 1, lines[k].rstrip()[:115]))
