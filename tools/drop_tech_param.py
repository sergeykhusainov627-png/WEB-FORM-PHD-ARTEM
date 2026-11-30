import io, re, hashlib

# ============ ФОРМА: P_SQL = маркер + тех.имена + CRLF + SQL ============
pf = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(pf, encoding='utf-8').read().replace('\r\n', '\n')
log = []

if 'C_TECH_MARKER' not in t:
    m = re.search(r'^(\s*)Const C_PARAM_P_TECH = "[^"]*";[^\n]*$', t, re.M)
    if m:
        t = t.replace(m.group(0), m.group(0) + '\n' + m.group(1) + 'Const C_TECH_MARKER = "[TECH]";   // маркер строки тех.имён в начале P_SQL')
        log.append('константа C_TECH_MARKER')

old = '''			Hyperlink.SetParamValue(C_PARAM_P_SQL, sql);
			Hyperlink.SetParamValue(C_PARAM_P_TECH, _sqlTech);'''
new = '''			// тех.имена передаются первой строкой внутри P_SQL (без отдельного параметра отчёта)
			Hyperlink.SetParamValue(C_PARAM_P_SQL, C_TECH_MARKER + _sqlTech + C_CRLF + sql);'''
if old in t:
    t = t.replace(old, new, 1)
    log.append('SafeGenerate: тех.имена внутри P_SQL')

if 'C_PARAM_P_TECH' in t:
    t = re.sub(r'\n\s*Const C_PARAM_P_TECH = "[^"]*";[^\n]*', '', t, count=1)
    log.append('удалена константа C_PARAM_P_TECH из формы')

io.open(pf, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
print('ФОРМА правок:', len(log))
for x in log:
    print('  - ' + x)
print('  строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(io.open(pf, 'rb').read()).hexdigest())

# ============ ОТЧЁТ: разбор маркера, без параметра P_TECH ============
pr = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
r = io.open(pr, encoding='utf-8').read().replace('\r\n', '\n')
log2 = []

if 'C_TECH_MARKER' not in r:
    m = re.search(r'^\tC_PARAM_SQL = "[^"]*";[^\n]*$', r, re.M)
    if m:
        r = r[:m.end()] + '\n\tC_TECH_MARKER = "[TECH]";   // маркер строки тех.имён в начале P_SQL' + r[m.end():]
        log2.append('константа C_TECH_MARKER в отчёте')
if 'C_PARAM_TECH' in r:
    r = re.sub(r'\n\tC_PARAM_TECH = "[^"]*";[^\n]*', '', r, count=1)
    log2.append('удалена константа C_PARAM_TECH из отчёта')

if '_techText' not in r:
    r = r.replace('\t_sqlText: String;', '\t_sqlText: String;\n\t_techText: String;', 1)
    log2.append('переменная _techText')

old_e = '''		techText := getParamText(Report, C_PARAM_TECH);'''
new_e = '''		techText := _techText;'''
if old_e in r:
    r = r.replace(old_e, new_e, 1)
    log2.append('executeAndDump: тех.имена из _techText')

# разбор маркера в loadQueryDataToSheet
m = re.search(r'\n(\s*)sql := getParamText\(Report, C_PARAM_SQL\);\n', r)
if m and 'StartsWith(C_TECH_MARKER)' not in r:
    ind = m.group(1)
    # объявить pos в Var-блоке функции
    fm = re.search(r'\nSub loadQueryDataToSheet\([^\n]*\n\tVar\n([\s\S]*?)\nBegin', r)
    if fm and 'pos: Integer;' not in fm.group(1):
        r = r[:fm.start(1)] + '\t\tpos: Integer;\n' + r[fm.start(1):]
    block = ('\t\tsql := getParamText(Report, C_PARAM_SQL);\n'
             '\t\t// если форма передала тех.имена первой строкой — отделяем их от SQL\n'
             '\t\t_techText := "";\n'
             '\t\tIf sql.StartsWith(C_TECH_MARKER) Then\n'
             '\t\t\tpos := sql.IndexOf(C_CRLF);\n'
             '\t\t\tIf pos >= 0 Then\n'
             '\t\t\t\t_techText := sql.SubString(C_TECH_MARKER.Length, pos - C_TECH_MARKER.Length);\n'
             '\t\t\t\tsql := sql.SubString(pos + C_CRLF.Length, sql.Length - pos - C_CRLF.Length);\n'
             '\t\t\tEnd If;\n'
             '\t\tEnd If;\n')
    r = r[:m.start()] + '\n' + block + r[m.end():]
    log2.append('loadQueryDataToSheet: отделение тех.имён от SQL')

io.open(pr, 'w', encoding='utf-8', newline='').write(r.replace('\n', '\r\n'))
print()
print('ОТЧЁТ правок:', len(log2))
for x in log2:
    print('  - ' + x)
print('  строк:', r.count('\n') + 1, '; SHA-256:', hashlib.sha256(io.open(pr, 'rb').read()).hexdigest())
print()
print('контроль C_PARAM_TECH: форма =', t.count('C_PARAM_TECH'), ', отчёт =', r.count('C_PARAM_TECH'))
print('контроль C_TECH_MARKER: форма =', t.count('C_TECH_MARKER'), ', отчёт =', r.count('C_TECH_MARKER'))
