import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ---------- 1. Константа P_TECH ----------
if 'C_PARAM_TECH' not in t:
    m = re.search(r'^([ \t]*)Const C_PARAM_SQL = "[^"]*";[^\n]*$', t, re.M)
    if m:
        t = t[:m.end()] + '\n' + m.group(1) + 'Const C_PARAM_TECH = "P_TECH";   // технические имена столбцов через |' + t[m.end():]
        log.append('константа C_PARAM_TECH')
    else:
        print('ВНИМАНИЕ: C_PARAM_SQL не найдена')

# ---------- 2. executeAndDump: тех.строка + сдвиг ----------
old_decl = '''	fieldCount, row, col, rowCount: Integer;'''
new_decl = '''	fieldCount, row, col, rowCount, techCount: Integer;
	techText: String;
	techParts: Array Of String;'''
if old_decl in t:
    t = t.replace(old_decl, new_decl, 1)
    log.append('переменные techText/techParts/techCount')

old_trace = '\twriteTrace(0, 0, sql);'
new_trace = '\t// полный текст SQL — в служебную колонку, вне таблицы данных\n\twriteTrace(C_TRACE_COL, 0, sql);'
if old_trace in t:
    t = t.replace(old_trace, new_trace, 1)
    log.append('SQL вынесен в служебную колонку (C_TRACE_COL)')

old_head = '''		fieldCount := cursorFieldCount(cur);
		step_Ok("3/4 запрос", "колонок в результате: " + fieldCount.ToString);
		For col := 1 To fieldCount Do
			writeText(1, col, cursorFieldName(cur, col - 1));
		End For;'''
new_head = '''		fieldCount := cursorFieldCount(cur);
		step_Ok("3/4 запрос", "колонок в результате: " + fieldCount.ToString);
		// 1-я строка — технические имена столбцов (передаются формой в P_TECH через |)
		techText := getParamText(Report, C_PARAM_TECH);
		techParts := techText.Split("|");
		techCount := techParts.Length;
		For col := 1 To fieldCount Do
			If (col - 1) < techCount Then
				writeText(0, col, String.Trim(techParts[col - 1] As String));
			Else
				writeText(0, col, "");
			End If;
		End For;
		// 2-я строка — наименования (алиасы SQL)
		For col := 1 To fieldCount Do
			writeText(1, col, cursorFieldName(cur, col - 1));
		End For;'''
if old_head in t:
    t = t.replace(old_head, new_head, 1)
    log.append('строка 0 = тех.имена, строка 1 = наименования')

# ---------- 3. formatSheet: жирные первые две строки ----------
old_fmt = '''		For col := 1 To colCount Do
			wsData.Cell(1, col).Style.Font.Bold := tristate.OnOption;
		End For;'''
new_fmt = '''		For col := 1 To colCount Do
			wsData.Cell(0, col).Style.Font.Bold := tristate.OnOption;
			wsData.Cell(1, col).Style.Font.Bold := tristate.OnOption;
		End For;'''
if old_fmt in t:
    t = t.replace(old_fmt, new_fmt, 1)
    log.append('formatSheet: жирные тех.имена и наименования')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
print('C_TRACE_COL:', t.count('C_TRACE_COL'), '; C_PARAM_TECH:', t.count('C_PARAM_TECH'))
