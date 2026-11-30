import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read()
lines = t.split('\n')

# покрытие
i = next(k for k, l in enumerate(lines) if 'Function nameColumnExpr' in l)
j = next(k for k in range(i, len(lines)) if 'End Function nameColumnExpr' in lines[k])
aliases = set()
for l in lines[i:j]:
    m = re.search(r'"(\w+)\.', l)
    if m:
        aliases.add(m.group(1))
i2 = next(k for k, l in enumerate(lines) if 'Function dictJoinText' in l)
j2 = next(k for k in range(i2, len(lines)) if 'End Function dictJoinText' in lines[k])
have = set(re.findall(r'If alias = "(\w+)" Then', '\n'.join(lines[i2:j2])))
print('нужных справочников (из nameColumnExpr):', len(aliases))
print('есть в dictJoinText:', len(have))
print('НЕ ХВАТАЕТ:', sorted(aliases - have) or '—')
print()

# примеры join-текста
print('=== примеры dictJoinText ===')
for k in range(i2, min(i2 + 12, j2)):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:160]))
print()
print('=== шаблон src: FROM/JOIN/плейсхолдер ===')
k = next(x for x, l in enumerate(lines) if '"    :DICT_JOINS"' in l)
for x in range(k - 2, k + 4):
    print('%5d | %s' % (x + 1, lines[x].rstrip()[:140]))
print()
print('=== buildSql: сборка соединений ===')
k = next(x for x, l in enumerate(lines) if 'joins := "";' in l)
for x in range(k, k + 18):
    print('%5d | %s' % (x + 1, lines[x].rstrip()[:130]))
