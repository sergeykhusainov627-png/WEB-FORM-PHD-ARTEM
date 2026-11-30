import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

# 1) объявить pos в Var-блоке loadQueryDataToSheet (первое вхождение sql: String; после сигнатуры функции)
m = re.search(r'(Sub loadQueryDataToSheet\(Report: IPrxReport\);\nVar\n)\tsql: String;', t)
if m and 'pos: Integer;' not in t[m.start():m.start() + 200]:
    t = t[:m.end()] + '\n\tpos: Integer;' + t[m.end():]
    print('объявлена pos в loadQueryDataToSheet')

# 2) выровнять отступы вставленного блока (двойной таб -> один)
t = t.replace('''	_sqlText := sql;
	If sql.IsEmpty Then''', '''	_sqlText := sql;
	If sql.IsEmpty Then''')
old_lines = [
    '\t\tsql := getParamText(Report, C_PARAM_SQL);',
    '\t\t// если форма передала тех.имена первой строкой — отделяем их от SQL',
    '\t\t_techText := "";',
    '\t\tIf sql.StartsWith(C_TECH_MARKER) Then',
    '\t\t\tpos := sql.IndexOf(C_CRLF);',
    '\t\t\tIf pos >= 0 Then',
    '\t\t\t\t_techText := sql.SubString(C_TECH_MARKER.Length, pos - C_TECH_MARKER.Length);',
    '\t\t\t\tsql := sql.SubString(pos + C_CRLF.Length, sql.Length - pos - C_CRLF.Length);',
    '\t\t\tEnd If;',
    '\t\tEnd If;',
]
new_lines = [
    '\tsql := getParamText(Report, C_PARAM_SQL);',
    '\t// если форма передала тех.имена первой строкой — отделяем их от SQL',
    '\t_techText := "";',
    '\tIf sql.StartsWith(C_TECH_MARKER) Then',
    '\t\tpos := sql.IndexOf(C_CRLF);',
    '\t\tIf pos >= 0 Then',
    '\t\t\t_techText := sql.SubString(C_TECH_MARKER.Length, pos - C_TECH_MARKER.Length);',
    '\t\t\tsql := sql.SubString(pos + C_CRLF.Length, sql.Length - pos - C_CRLF.Length);',
    '\t\tEnd If;',
    '\tEnd If;',
]
for o, n in zip(old_lines, new_lines):
    t = t.replace(o, n, 1)
print('отступы выровнены')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

lines = t.split('\n')
for i, l in enumerate(lines, 1):
    if 'loadQueryDataToSheet' in l or 'pos:' in l or 'pos :=' in l:
        print('%4d | %s' % (i, l.rstrip()[:110]))
