import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

# все обработчики OnSelectionChange для D_*
print('=== все D_*OnSelectionChange ===')
for i, l in enumerate(lines):
    m = re.match(r'^\s*Sub (D_\w+OnSelectionChange);', l)
    if m:
        j = i
        while j < len(lines) and not re.match(r'^\s*End Sub ' + m.group(1), lines[j]):
            j += 1
        body = [x.strip() for x in lines[i + 1:j] if x.strip()]
        print('--- %s ---' % m.group(1))
        for b in body:
            print('   ', b[:130])

print()
print('=== объявления WebDimensionCombo ===')
for i, l in enumerate(lines, 1):
    if 'WebDimensionCombo' in l and ':' in l:
        print('%5d | %s' % (i, l.strip()[:110]))
