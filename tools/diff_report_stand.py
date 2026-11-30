import io, re, difflib

stand = r'C:\Users\Manya\Downloads\MOD_MAIN_ANALYSIS_TEP (1).txt'
repo = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'

a = io.open(stand, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n').split('\n')
b = io.open(repo, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
print('стенд: %d строк; репозиторий: %d строк' % (len(a), len(b)))
sm = difflib.SequenceMatcher(None, a, b)
ops = [op for op in sm.get_opcodes() if op[0] != 'equal']
print('различий (блоков):', len(ops))
for tag, i1, i2, j1, j2 in ops:
    print('--- %s stand[%d:%d] repo[%d:%d]' % (tag, i1 + 1, i2, j1 + 1, j2))
    for l in a[i1:i2]:
        print('  C: ' + l.rstrip()[:130])
    for l in b[j1:j2]:
        print('  R: ' + l.rstrip()[:130])
    print()

print('=== стенд: процедуры ===')
for i, l in enumerate(a, 1):
    m = re.match(r'^\s*(Sub|Function)\s+(\w+)', l)
    if m:
        print('%4d | %s %s' % (i, m.group(1), m.group(2)))
print()
print('=== стенд: константы ===')
for i, l in enumerate(a, 1):
    if re.match(r'^\s*C_\w+ = |^\s*WS_\w+ = ', l):
        print('%4d | %s' % (i, l.strip()[:110]))
