import io, re, hashlib, difflib

src = r'C:\Users\Manya\Downloads\MOD_MAIN_ANALYSIS_TEP (1).txt'
repo = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'

t = io.open(src, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n')
log = []

# ===== 1. Константы: C_TECH_MARKER, без C_PARAM_TECH =====
if 'C_TECH_MARKER' not in t:
    m = re.search(r'^\tC_PARAM_SQL = "[^"]*";[^\n]*$', t, re.M)
    t = t[:m.end()] + '\n\tC_TECH_MARKER = "[TECH]";   // маркер строки тех.имён в начале P_SQL' + t[m.end():]
    log.append('C_TECH_MARKER')

# ===== 2. Модульная переменная _techText =====
if '_techText' not in t:
    t = t.replace('\t_sqlText: String;', '\t_sqlText: String;\n\t_techText: String;', 1)
    log.append('_techText')

# ===== 3. loadQueryDataToSheet: разбор маркера =====
m = re.search(r'\n(\s*)sql := getParamText\(Report, C_PARAM_SQL\);\n', t)
if m and 'StartsWith(C_TECH_MARKER)' not in t:
    ind = m.group(1)
    block = ('\tsql := getParamText(Report, C_PARAM_SQL);\n'
             '\t// если форма передала тех.имена первой строкой — отделяем их от SQL\n'
             '\t_techText := "";\n'
             '\tIf sql.StartsWith(C_TECH_MARKER) Then\n'
             '\t\tpos := sql.IndexOf(C_CRLF);\n'
             '\t\tIf pos >= 0 Then\n'
             '\t\t\t_techText := sql.SubString(C_TECH_MARKER.Length, pos - C_TECH_MARKER.Length);\n'
             '\t\t\tsql := sql.SubString(pos + C_CRLF.Length, sql.Length - pos - C_CRLF.Length);\n'
             '\t\tEnd If;\n'
             '\tEnd If;\n')
    t = t[:m.start()] + '\n' + block + t[m.end():]
    log.append('разбор маркера')
# объявить pos
m = re.search(r'(Sub loadQueryDataToSheet\(Report: IPrxReport\);\nVar\n)\tsql: String;', t)
if m and 'pos: Integer;' not in t[m.start():m.start() + 200]:
    t = t[:m.end()] + '\n\tpos: Integer;' + t[m.end():]
    log.append('pos: Integer')

# ===== 4. executeAndDump: тех.строка + сдвиг =====
if 'techCount' not in t:
    t = t.replace('\tfieldCount, row, col, rowCount: Integer;',
                  '\tfieldCount, row, col, rowCount, techCount: Integer;\n\ttechText: String;\n\ttechParts: Array Of String;', 1)
    log.append('переменные тех.строки')
old_trace = '\twriteTrace(0, 0, sql);'
if old_trace in t:
    t = t.replace(old_trace, '\t// полный текст SQL — в служебную колонку, вне таблицы данных\n\twriteTrace(C_TRACE_COL, 0, sql);', 1)
    log.append('SQL в служебную колонку')
old_head = '''		fieldCount := cursorFieldCount(cur);
		step_Ok("3/4 запрос", "колонок в результате: " + fieldCount.ToString);
		For col := 1 To fieldCount Do
			writeText(1, col, cursorFieldName(cur, col - 1));
		End For;'''
new_head = '''		fieldCount := cursorFieldCount(cur);
		step_Ok("3/4 запрос", "колонок в результате: " + fieldCount.ToString);
		// 1-я строка — технические имена столбцов (передаются формой в начале P_SQL через |)
		techText := _techText;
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

# ===== 5. formatSheet: жирные две шапочные строки =====
old_fmt = '''		For col := 1 To colCount Do
			wsData.Cell(1, col).Style.Font.Bold := tristate.OnOption;
		End For;'''
new_fmt = '''		For col := 1 To colCount Do
			wsData.Cell(0, col).Style.Font.Bold := tristate.OnOption;
			wsData.Cell(1, col).Style.Font.Bold := tristate.OnOption;
		End For;'''
if old_fmt in t:
    t = t.replace(old_fmt, new_fmt, 1)
    log.append('жирные тех.имена и наименования')

print('применено правок:', len(log))
for x in log:
    print('  - ' + x)

# ===== 6. Сравнение с текущим репозиторием =====
a = t.split('\n')
b = io.open(repo, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
sm = difflib.SequenceMatcher(None, a, b)
ops = [op for op in sm.get_opcodes() if op[0] != 'equal']
print()
print('строк в пропатченном стендовом файле:', len(a), '; в репозитории:', len(b))
print('различий (блоков):', len(ops))
for tag, i1, i2, j1, j2 in ops[:10]:
    print('--- %s stand[%d:%d] repo[%d:%d]' % (tag, i1 + 1, i2, j1 + 1, j2))
    for l in a[i1:i2][:6]:
        print('  S: ' + l.rstrip()[:120])
    for l in b[j1:j2][:6]:
        print('  R: ' + l.rstrip()[:120])

with io.open(r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\tools\_patched_from_stand.fore', 'w', encoding='utf-8', newline='') as f:
    f.write(t.replace('\n', '\r\n'))
print()
print('сохранён tools/_patched_from_stand.fore; SHA-256:', hashlib.sha256(t.replace('\n', '\r\n').encode('utf-8')).hexdigest())
