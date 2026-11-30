import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
t = '\n'.join(lines)

print('=== позиции :ANALYTIC_SET в шаблоне SQL ===')
for i, l in enumerate(lines, 1):
    if ':ANALYTIC_SET' in l:
        print('%5d | %s' % (i, l.strip()[:120]))

print()
print('=== CollectIfChecked (какие чек-боксы собираются) ===')
for i, l in enumerate(lines, 1):
    if 'CollectIfChecked(' in l and not re.match(r'^\s*Sub', l):
        print('%5d | %s' % (i, l.strip()[:110]))

print()
print('=== _fieldIds.Add ===')
cnt = 0
for i, l in enumerate(lines, 1):
    if '_fieldIds.Add(' in l:
        cnt += 1
        if cnt <= 40:
            print('%5d | %s' % (i, l.strip()[:100]))
print('  всего:', cnt)

print()
print('=== _sqlExtra* / _sqlTech ===')
for i, l in enumerate(lines, 1):
    if re.search(r'_sqlExtra|_sqlTech|_sqlStatus|_sqlSqlLength|_sqlRowCount', l) and ('String;' in l or 'StringList' in l or 'Integer;' in l):
        print('%5d | %s' % (i, l.strip()[:110]))

print()
print('=== listTextSep / analyticSetArray / addExtraForType ===')
for name in ('listTextSep', 'analyticSetArray', 'addExtraForType', 'addExtraForTypes', 'addExtraColumn'):
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    print('%-20s %s' % (name, ('стр.' + str(i + 1)) if i is not None else 'НЕ НАЙДЕНО'))
