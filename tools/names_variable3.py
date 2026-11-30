import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ================= 1. Константа и переменная =================
if 'C_NAME_MARKER' not in t:
    m = re.search(r'^\tC_TECH_MARKER = "[^"]*";[^\n]*$', t, re.M)
    t = t[:m.end()] + '\n\tC_NAME_MARKER = "[NAME]";   // маркер строки наименований столбцов' + t[m.end():]
    log.append('C_NAME_MARKER')
if '_namesText' not in t:
    t = t.replace('\t_techText: String;', '\t_techText: String;\n\t_namesText: String;', 1)
    log.append('_namesText')

# ================= 2. loadQueryDataToSheet: разбор [NAME] =================
if '_namesText := "";' not in t:
    anchor = '''	End If;
	_sqlText := sql;'''
    block = '''	End If;
	// если форма передала наименования столбцов строкой — отделяем их от SQL
	_namesText := "";
	If sql.StartsWith(C_NAME_MARKER) Then
		pos := sql.IndexOf(C_CRLF);
		If pos >= 0 Then
			_namesText := sql.SubString(C_NAME_MARKER.Length, pos - C_NAME_MARKER.Length);
			sql := sql.SubString(pos + C_CRLF.Length, sql.Length - pos - C_CRLF.Length);
		End If;
	End If;
	_sqlText := sql;'''
    if anchor in t:
        t = t.replace(anchor, block, 1)
        log.append('loadQueryDataToSheet: разбор [NAME]')

# ================= 3. executeAndDump: строка 1 из _namesText =================
old = '''		// 2-я строка — наименования (алиасы SQL)
		For col := 1 To fieldCount Do
			writeText(1, col, cursorFieldName(cur, col - 1));
		End For;'''
new = '''		// 2-я строка — наименования столбцов
		namesText := _namesText;
		namesParts := namesText.Split("|");
		namesCount := namesParts.Length;
		For col := 1 To fieldCount Do
			If (col - 1) < namesCount Then
				writeText(1, col, String.Trim(namesParts[col - 1] As String));
			Else
				writeText(1, col, cursorFieldName(cur, col - 1));
			End If;
		End For;'''
if old in t:
    t = t.replace(old, new, 1)
    log.append('executeAndDump: наименования из [NAME] (с запасным вариантом — алиасы SQL)')

# переменные
if 'namesCount' not in t.split('executeAndDump')[1][:300]:
    t = t.replace('\tfieldCount, row, col, rowCount, techCount: Integer;\n\ttechText: String;\n\ttechParts: Array Of String;',
                  '\tfieldCount, row, col, rowCount, techCount, namesCount: Integer;\n\ttechText, namesText: String;\n\ttechParts, namesParts: Array Of String;', 1)
    log.append('переменные namesText/namesParts/namesCount')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
