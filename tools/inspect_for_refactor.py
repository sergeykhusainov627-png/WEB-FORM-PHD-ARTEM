import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

def show(name, limit=200):
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    if i is None:
        print('=== %s: НЕ НАЙДЕНО ===' % name)
        return
    j = i
    while j < len(lines) and not re.match(r'^\s*End\s+(Sub|Function)\s+' + name, lines[j]):
        j += 1
    print('=== %s (%d..%d, %d строк) ===' % (name, i + 1, j + 1, j - i + 1))
    for k in range(i, min(j + 1, i + limit)):
        print('%5d | %s' % (k + 1, lines[k].rstrip()[:125]))
    print()

show('InitOutputFieldIds', 30)
show('logRecord', 30)
show('logCut', 25)
show('logLong', 30)
show('addExtraForType', 45)
