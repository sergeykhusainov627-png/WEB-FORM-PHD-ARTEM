import io, re, difflib

stand = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (1).txt'
repo = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
second = r'C:\Users\Manya\Downloads\WFRM_PRX_PKR_PLN (5).txt'

a = io.open(stand, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n').split('\n')
b = io.open(repo, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

sm = difflib.SequenceMatcher(None, a, b)
ops = [op for op in sm.get_opcodes() if op[0] != 'equal']
print('=== ПОЛНЫЙ diff (все блоки) ===')
for tag, i1, i2, j1, j2 in ops:
    print('--- %s stand[%d:%d] repo[%d:%d]' % (tag, i1 + 1, i2, j1 + 1, j2))
    for l in a[i1:i2]:
        print('  C: ' + l.rstrip()[:150])
    for l in b[j1:j2]:
        print('  R: ' + l.rstrip()[:150])
    print()

# новые процедуры стенда — показать тела
print('=== новые процедуры стенда ===')
for name in ('BTN_FIELDS_NONS3OnClick', 'BTN_KEYFIGURES2OnClick', 'BTN_KEYFIGURES3OnClick',
             'BTN_KEYFIGURESOnClick', 'FIELDS_NONS2OnClick', 'FIELDS_NONSOnClick', 'errText', 'setField'):
    i = next((k for k, l in enumerate(a) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    if i is None:
        continue
    j = i
    while j < len(a) and not re.match(r'^\s*End\s+(Sub|Function)\s+' + name, a[j]):
        j += 1
    print('--- %s (%d..%d) ---' % (name, i + 1, j + 1))
    for k in range(i, min(j + 1, i + 30)):
        print('%4d | %s' % (k + 1, a[k].rstrip()[:130]))
    print()

# вторая форма: список процедур
c = io.open(second, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n').split('\n')
print('=== вторая форма WFRM_PRX_PKR_PLN: процедуры ===')
for i, l in enumerate(c, 1):
    m = re.match(r'^\s*(Sub|Function)\s+(\w+)', l)
    if m:
        print('%4d | %s %s' % (i, m.group(1), m.group(2)))
