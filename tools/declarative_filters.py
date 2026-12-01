import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
t = '\n'.join(lines)
log = []

# ---------- 1. разобрать фильтры из шаблона ----------
start = next(k for k, l in enumerate(lines) if 'WHERE D.IS_TEMPORARY = 2' in l)
end = next(k for k in range(start, len(lines)) if 'Main_Data AS (' in lines[k])

defs = []   # "field|PARAM|kind"
for k in range(start, end):
    l = lines[k]
    m = re.search(r'"\s*AND \((TBL\.)?([A-Z_0-9]+)\s+IN \(:([A-Z_0-9]+)\)', l)
    if m:
        field = ('TBL.' if m.group(1) else 'D.') + m.group(2)
        defs.append('%s|%s|IN' % (field, m.group(3)))
        continue
    m2 = re.search(r'"\s*AND \((D\.[A-Z_0-9]+)\s+IN \(:([A-Z_0-9]+)\)', l)
    if m2:
        defs.append('%s|%s|IN' % (m2.group(1), m2.group(2)))
        continue
    m3 = re.search(r'"\s*AND \(TO_DATE\(D\.([A-Z_0-9]+)', l)
    if m3:
        defs.append('D.%s|%s|DATE' % (m3.group(1), m3.group(1)))
        continue
    m4 = re.search(r'"\s*AND \((D\.[A-Z_0-9]+)\s+ILIKE.*:([A-Z_0-9]+)', l)
    if m4:
        defs.append('%s|%s|LIKE' % (m4.group(1), m4.group(2)))

print('разобрано фильтров:', len(defs))
print('примеры:', defs[:3], '…', defs[-3:])

# ---------- 2. константа со списком ----------
if 'Const C_FILTERS' not in t:
    joined = ';'.join(defs)
    # разбить на строки по 4 определения
    chunks = [defs[i:i + 4] for i in range(0, len(defs), 4)]
    body = ('\n\t\t+ "' + ';'.join(chunks[0]) + ';"\n'
            + '\n'.join('\t\t+ "' + ';'.join(c) + ';"' for c in chunks[1:]))
    const = ('\t// Декларативный список фильтров: "поле|параметр|вид" (IN / DATE / LIKE)\n'
             '\tConst C_FILTERS =\n' + body + ';\n')
    m = re.search(r'\n(\s*)Const C_FILTER_PARAMS = ', t)
    t = t[:m.start()] + '\n' + const + t[m.start():]
    log.append('добавлена Const C_FILTERS (%d фильтров)' % len(defs))

# ---------- 3. заменить блок фильтров в шаблоне ----------
lines = t.split('\n')
start = next(k for k, l in enumerate(lines) if 'WHERE D.IS_TEMPORARY = 2' in l)
end = next(k for k in range(start, len(lines)) if 'Main_Data AS (' in lines[k])
# оставляем строку WHERE (start) и вставляем плейсхолдер
lines[start + 1:end] = ['\t\t+ "        :FILTERS" + C_CRLF']
t = '\n'.join(lines)
log.append('блок из %d строк фильтров заменён на :FILTERS' % (end - start - 1))

# ---------- 4. функция сборки фильтров ----------
if 'Function buildFilterSql' not in t:
    func = '''
	/// <summary>Декларативная сборка блока фильтров по C_FILTERS</summary>
	Function buildFilterSql: String;
	Var
		defs: Array Of String;
		parts: Array Of String;
		i: Integer;
		res, entry, field, paramId, kind: String;
	Begin
		res := "";
		defs := C_FILTERS.Split(";");
		For i := 0 To defs.Length - 1 Do
			entry := String.Trim(defs[i] As String);
			If entry.IsEmpty Then
				Continue;
			End If;
			parts := entry.Split("|");
			If parts.Length < 2 Then
				Continue;
			End If;
			field := parts[0] As String;
			paramId := parts[1] As String;
			kind := "IN";
			If parts.Length > 2 Then
				kind := parts[2] As String;
			End If;
			If kind = "DATE" Then
				res := res + "        AND (TO_DATE(" + field + ", 'YYYY-MM-DD')" + C_CRLF
					+ "                IN (TO_DATE(:" + paramId + ", 'YYYY-MM-DD')) OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
			Else
				If kind = "LIKE" Then
					res := res + "        AND (" + field + " ILIKE '%' || :" + paramId + " || '%' OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
				Else
					res := res + "        AND (" + field + " IN (:" + paramId + ") OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;
'''
    m = re.search(r'\n\tFunction buildSql: String;', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена buildFilterSql')

# ---------- 5. подстановка :FILTERS в buildSql ----------
if ':FILTERS' in t and 'String.Replace(sql, ":FILTERS"' not in t:
    anchor = '\t\tTry\n\t\t\tIf Not IsNull(Hyperlink.ParameterManager) Then'
    new = '\t\tsql := String.Replace(sql, ":FILTERS", buildFilterSql);\n' + anchor
    if anchor in t:
        t = t.replace(anchor, new, 1)
        log.append('buildSql: подстановка :FILTERS')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
