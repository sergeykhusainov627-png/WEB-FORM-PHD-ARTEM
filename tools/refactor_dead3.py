import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

# 1) удалить функцию selectionsDebugText
i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Function selectionsDebugText\b', l)), None)
if i is not None:
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function selectionsDebugText;', lines[k]))
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    del lines[s:j + 1]
    log.append('удалена selectionsDebugText')

# 2) удалить _sqlNames: String;
for k in range(len(lines) - 1, -1, -1):
    if re.match(r'^\s*_sqlNames\s*:\s*String;\s*$', lines[k]):
        del lines[k]
        log.append('удалено объявление _sqlNames')

# 3) убрать refsNames из объявления
for k in range(len(lines) - 1, -1, -1):
    if 'refsNames, extraCaps: String;' in lines[k]:
        lines[k] = lines[k].replace('refsNames, extraCaps: String;', 'extraCaps: String;')
        log.append('убран refsNames из объявления')

# 4) обновить устаревшие комментарии про EXTRA_NAMES
for k in range(len(lines)):
    if 'EXTRA_NAMES' in lines[k] and '//' in lines[k]:
        lines[k] = lines[k].replace('EXTRA_FIELDS / EXTRA_NAMES', 'EXTRA_FIELDS')

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('selectionsDebugText', '_sqlNames', 'refsNames', 'extraCaps'):
    print('  %-22s осталось: %d' % (sym, len(re.findall(r'\b' + re.escape(sym) + r'\b', t))))
