import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
t = '\n'.join(lines)

print('=== обработчики OnSelectionChange (D_*) ===')
for i, l in enumerate(lines):
    m = re.match(r'^\s*Sub (D_\w+OnSelectionChange);', l)
    if m:
        j = i
        while j < len(lines) and not re.match(r'^\s*End Sub ' + m.group(1), lines[j]):
            j += 1
        body = [x.strip() for x in lines[i + 1:j] if x.strip() and x.strip() != 'Begin']
        print('%-32s %s' % (m.group(1), ' | '.join(body)[:110]))

print()
print('=== обработчики OnChange (CB_*) — сколько и что делают ===')
cnt = 0
sample = {}
for i, l in enumerate(lines):
    m = re.match(r'^\s*Sub (CB_\w+OnChange);', l)
    if m:
        cnt += 1
        j = i
        while j < len(lines) and not re.match(r'^\s*End Sub ' + m.group(1), lines[j]):
            j += 1
        body = [x.strip() for x in lines[i + 1:j] if x.strip() and x.strip() != 'Begin']
        key = ' | '.join(body)
        sample[key] = sample.get(key, 0) + 1
print('всего CB_*OnChange:', cnt)
for k, v in sample.items():
    print('  %3d × %s' % (v, k[:110]))

print()
print('=== fillFieldListByStatusFlag ===')
i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Sub fillFieldListByStatusFlag', l)), None)
if i is not None:
    j = i
    while j < len(lines) and not re.match(r'^\s*End Sub fillFieldListByStatusFlag', lines[j]):
        j += 1
    for k in range(i, j + 1):
        print('%5d | %s' % (k + 1, lines[k].rstrip()[:125]))

print()
print('=== paramText / paramLiterals / params ===')
for i, l in enumerate(lines, 1):
    if re.search(r'\bparamText\b|\bparamLiterals\b|ParameterManager|\bparams\b', l):
        print('%5d | %s' % (i, l.strip()[:130]))
