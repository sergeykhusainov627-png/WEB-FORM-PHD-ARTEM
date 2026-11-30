import io, re, difflib

stand = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (1).txt'
repo = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'

a = io.open(stand, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n').split('\n')
b = io.open(repo, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

print('стенд: %d строк; репозиторий: %d строк' % (len(a), len(b)))
sm = difflib.SequenceMatcher(None, a, b)
ops = [op for op in sm.get_opcodes() if op[0] != 'equal']
print('различий (блоков):', len(ops))
only_stand = only_repo = 0
for tag, i1, i2, j1, j2 in ops:
    if tag in ('delete', 'replace'):
        only_stand += i2 - i1
    if tag in ('insert', 'replace'):
        only_repo += j2 - j1
print('только на стенде:', only_stand, '; только в репозитории:', only_repo)
print()

# процедуры, которых нет в репозитории / наоборот
def procs(lines):
    return {m.group(2) for i, l in enumerate(lines) for m in [re.match(r'^\s*(Sub|Function)\s+(\w+)', l)] if m}

pw = procs(a)
pr = procs(b)
print('процедуры только на стенде (%d):' % len(pw - pr))
for x in sorted(pw - pr):
    print('  +', x)
print()
print('процедуры только в репозитории (%d):' % len(pr - pw))
for x in sorted(pr - pw):
    print('  -', x)
print()

print('=== блоки различий с содержимым (первые 40 строк каждого) ===')
for tag, i1, i2, j1, j2 in ops:
    print('--- %s stand[%d:%d] repo[%d:%d]' % (tag, i1 + 1, i2, j1 + 1, j2))
    for l in a[i1:min(i2, i1 + 12)]:
        print('  C: ' + l.rstrip()[:130])
    for l in b[j1:min(j2, j1 + 12)]:
        print('  R: ' + l.rstrip()[:130])
    print()
