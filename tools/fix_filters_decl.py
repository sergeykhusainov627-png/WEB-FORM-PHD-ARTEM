import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ---------- 1. Const C_FILTERS (с конкатенацией) -> Function filtersDefs ----------
m = re.search(r'\n\t// Декларативный список фильтров[^\n]*\n\tConst C_FILTERS =\n([\s\S]*?);\n', t)
if m:
    body = m.group(1).strip()
    # body = + "..." + "..." ;
    lines_def = [l.strip() for l in body.split('\n') if l.strip()]
    # склеить в Return-выражение
    expr = ' + '.join(re.sub(r'^\+\s*', '', l).rstrip(';').strip() for l in lines_def)
    func = ('\t// Декларативный список фильтров: "поле|параметр|вид" (IN / DATE / LIKE)\n'
            '\tFunction filtersDefs: String;\n'
            '\tBegin\n'
            '\t\tReturn ' + expr + ';\n'
            '\tEnd Function filtersDefs;\n')
    t = t[:m.start()] + '\n' + func + t[m.end():]
    log.append('Const C_FILTERS -> Function filtersDefs')

# ---------- 2. вернуть закрывающую скобку src после :FILTERS ----------
if ':FILTERS' in t and re.search(r':FILTERS" \+ C_CRLF\n\t\t\+ "Main_Data AS', t):
    t = t.replace('\t\t+ "        :FILTERS" + C_CRLF\n\t\t+ "Main_Data AS (',
                  '\t\t+ "        :FILTERS" + C_CRLF\n\t\t+ ")," + C_CRLF\n\t\t+ "Main_Data AS (', 1)
    log.append('возвращена закрывающая скобка src (,)')
else:
    print('проверка скобки: шаблон:', ':FILTERS' in t)

# ---------- 3. заменить C_FILTERS -> filtersDefs / C_FILTERS.Split ----------
t = t.replace('defs := C_FILTERS.Split(";");', 'defs := filtersDefs.Split(";");')
log.append('buildFilterSql: defs := filtersDefs.Split(";")')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
lines = t.split('\n')
print('=== filtersDefs ===')
i = next((k for k, l in enumerate(lines) if 'Function filtersDefs' in l), None)
if i is not None:
    for k in range(i, min(i + 6, len(lines))):
        print('%5d | %s' % (k + 1, lines[k].rstrip()[:140]))
print()
print('=== шаблон src: WHERE/FILTERS/) ===')
s = next(k for k, l in enumerate(lines) if 'WHERE D.IS_TEMPORARY = 2' in l)
for k in range(s - 1, s + 5):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:130]))
