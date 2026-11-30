import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
print('=== 2715..2765 (шаблон + подстановки) ===')
for k in range(2714, min(2766, len(lines))):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:135]))
print()
print('=== buildExtraFields: конец (extra lists -> _sqlExtra*) ===')
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Sub buildExtraFields', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Sub buildExtraFields', lines[k]))
for k in range(i, j + 1):
    s = lines[k]
    if re.search(r'exprs|names|techs|_sqlExtra|StringList\.Create|addExtraForType|listTextSep', s):
        print('%5d | %s' % (k + 1, s.rstrip()[:135]))
