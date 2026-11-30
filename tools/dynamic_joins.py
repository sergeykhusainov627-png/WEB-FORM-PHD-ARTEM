import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

base = next(k for k, l in enumerate(lines) if 'JOIN TBL_FAP_MULT TBL' in l)
whr = next(k for k in range(base, len(lines)) if 'WHERE D.IS_TEMPORARY = 2' in lines[k])

# разбор блоков LEFT JOIN
joins = []
cur = None
for l in lines[base:whr]:
    if 'LEFT JOIN ' in l:
        if cur:
            joins.append(cur)
        cur = [l]
    elif cur is not None:
        cur.append(l)
if cur:
    joins.append(cur)

def alias_of(block):
    for l in block:
        m = re.search(r'\+ "   (\w+)" \+ C_CRLF', l)
        if m:
            return m.group(1)
    return None

def to_expr(block):
    parts = []
    for l in block:
        s = l.strip()
        if s.startswith('+ '):
            s = s[2:]
        parts.append(s)
    return ' + '.join(parts)

parsed = []   # (alias, expr)
for b in joins:
    a = alias_of(b)
    if a:
        parsed.append((a, to_expr(b)))
print('соединений разобрано:', len(parsed), '/', len(joins))

# ===== 1. Заменяем статический блок на плейсхолдер =====
if ':DICT_JOINS' not in '\n'.join(lines):
    lines = lines[:base] + ['\t\t+ "    :DICT_JOINS" + C_CRLF'] + lines[whr:]
    log.append('статический блок LEFT JOIN заменён на :DICT_JOINS')
t = '\n'.join(lines)

# ===== 2. Функция dictJoinText(alias) =====
if 'Function dictJoinText' not in t:
    cases = []
    for a, e in parsed:
        cases.append('\t\tIf alias = "%s" Then\n\t\t\tReturn %s;\n\t\tEnd If;' % (a, e))
    func = '''
	/// <summary>Текст LEFT JOIN справочника по псевдониму (только нужные соединения)</summary>
	Function dictJoinText(alias: String): String;
	Begin
''' + '\n'.join(cases) + '''
		Return "";
	End Function dictJoinText;
'''
    m = re.search(r'\n\s*End Class\s+ANALIZ_TEP_FORM_ON_SHOW;', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена dictJoinText (%d соединений)' % len(parsed))

# ===== 3. buildSql: сборка нужных соединений =====
if 'joins := ""' not in t:
    anchor = '\t\tsql := String.Replace(sql, ":NAME_COLUMNS", srcNames);'
    block = anchor + '''
		// соединения со справочниками — только для выводимых пар наименований
		joins := "";
		usedAliases := New StringList.Create;
		For i := 0 To techs.Count - 1 Do
			fld := techs.Item(i) As String;
			If fld.EndsWith("_name") Then
				expr := nameColumnExpr(fld);
				pos := expr.IndexOf(".");
				If pos > 0 Then
					alias := expr.SubString(0, pos);
					If usedAliases.IndexOf(alias) < 0 Then
						usedAliases.Add(alias);
						joins := joins + dictJoinText(alias);
					End If;
				End If;
			End If;
		End For;
		sql := String.Replace(sql, ":DICT_JOINS", joins);'''
    t = t.replace(anchor, block, 1)
    log.append('buildSql: динамические соединения по выбранным парам')

# переменные
if 'joins, alias' not in t:
    t = t.replace('\t\tsrcD, srcNames, fld, expr: String;',
                  '\t\tsrcD, srcNames, fld, expr, joins, alias: String;\n\t\tusedAliases: StringList;\n\t\tpos2: Integer;', 1)
    log.append('переменные joins/alias/usedAliases')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
