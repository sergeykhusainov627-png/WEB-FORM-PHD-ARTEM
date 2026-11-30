import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

def show(name, maxlines=45):
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    if i is None:
        print('=== %s: НЕ НАЙДЕНО ===' % name)
        return
    j = i
    while j < len(lines) and not re.match(r'^\s*End\s+(Sub|Function)\s+' + name, lines[j]):
        j += 1
    print('=== %s (%d..%d) ===' % (name, i + 1, j + 1))
    for k in range(i, min(j + 1, i + maxlines)):
        print('%5d | %s' % (k + 1, lines[k].rstrip()[:125]))
    if j - i + 1 > maxlines:
        print('   … ещё %d строк' % (j - i + 1 - maxlines))
    print()

show('addExtraForType')
show('addExtraColumn')
print('=== buildSql: фрагмент с подстановкой аналитик ===')
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Function buildSql', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function buildSql', lines[k]))
for k in range(i, min(j + 1, i + 200)):
    s = lines[k]
    if re.search(r'ANALYTIC_SET|analyticSetArray|EXTRA_FIELDS|EXTRA_NAMES|REF_COLUMNS|function|Function|End Function|String.Replace', s):
        print('%5d | %s' % (k + 1, s.rstrip()[:125]))
print()
print('=== addPeriodIfChecked / extra-поля ===')
show('addPeriodIfChecked', 20)
