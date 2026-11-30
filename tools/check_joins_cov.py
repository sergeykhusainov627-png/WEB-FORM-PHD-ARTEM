import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read()
lines = t.split('\n')

# alias'ы из nameColumnExpr
i = next(k for k, l in enumerate(lines) if 'Function nameColumnExpr' in l)
j = next(k for k in range(i, len(lines)) if 'End Function nameColumnExpr' in lines[k])
aliases = set()
for l in lines[i:j]:
    m = re.search(r'"(\w+)\.', l)
    if m:
        aliases.add(m.group(1))
print('справочных alias в nameColumnExpr:', len(aliases))

# alias'ы в dictJoinText
i2 = next(k for k, l in enumerate(lines) if 'Function dictJoinText' in l)
j2 = next(k for k in range(i2, len(lines)) if 'End Function dictJoinText' in lines[k])
have = set(re.findall(r'If alias = "(\w+)" Then', '\n'.join(lines[i2:j2])))
print('соединений в dictJoinText:', len(have))
missing = sorted(aliases - have)
print('НЕ ХВАТАЕТ соединений для:', missing)
print()

# декларации переменных buildSql
i3 = next(k for k, l in enumerate(lines) if re.match(r'^\s*Function buildSql', l))
print('=== buildSql: заголовок ===')
for k in range(i3, i3 + 14):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:125]))
print()
print('=== buildSql: новый блок (joins) ===')
i4 = next(k for k, l in enumerate(lines) if 'joins := "";' in l)
for k in range(i4 - 2, i4 + 20):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:125]))
