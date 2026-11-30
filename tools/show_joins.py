import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

# границы блока соединений: после JOIN TBL_FAP_MULT ... ON ... до WHERE D.IS_TEMPORARY
base = next(k for k, l in enumerate(lines) if 'JOIN TBL_FAP_MULT TBL' in l)
whr = next(k for k in range(base, len(lines)) if 'WHERE D.IS_TEMPORARY = 2' in lines[k])
print('JOIN TBL на строке', base + 1, '; WHERE на', whr + 1)
block = lines[base:whr]
print('строк в блоке соединений:', len(block))

# разбор на блоки: каждый начинается с LEFT JOIN
joins = []
cur = None
for l in block:
    if 'LEFT JOIN ' in l:
        if cur:
            joins.append(cur)
        cur = [l]
    elif cur is not None:
        cur.append(l)
if cur:
    joins.append(cur)

print('найдено соединений:', len(joins))
print()
for j in joins[:3]:
    for l in j:
        print('   ', l.strip()[:140])
    print()
print('...')
print()
for j in joins[-3:]:
    for l in j:
        print('   ', l.strip()[:140])
    print()
