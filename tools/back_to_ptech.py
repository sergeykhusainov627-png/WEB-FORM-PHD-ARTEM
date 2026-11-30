import io, re, hashlib

# ================= ФОРМА =================
p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# 1) константа P_TECH
if 'Const C_PARAM_P_TECH' not in t:
    m = re.search(r'^(\s*)Const C_PARAM_P_SQL = "[^"]*";[^\n]*$', t, re.M)
    t = t[:m.end()] + '\n' + m.group(1) + 'Const C_PARAM_P_TECH = "P_TECH";   // технические имена столбцов (строка через |)' + t[m.end():]
    log.append('C_PARAM_P_TECH')

# 2) убрать маркеры (они больше не нужны)
for name in ('C_TECH_MARKER', 'C_NAME_MARKER'):
    if name in t:
        t = re.sub(r'\n\s*Const ' + name + r' = "[^"]*";[^\n]*', '', t, count=1)
        log.append('удалена константа ' + name)

# 3) SafeGenerate: P_SQL = чистый SQL, P_TECH = тех.имена
old = 'Hyperlink.SetParamValue(C_PARAM_P_SQL, C_TECH_MARKER + _sqlTech + C_CRLF + C_NAME_MARKER + _sqlNames + C_CRLF + sql);'
new = ('Hyperlink.SetParamValue(C_PARAM_P_SQL, sql);\n'
       '\t\t\t// технические имена — отдельным параметром отчёта\n'
       '\t\t\tHyperlink.SetParamValue(C_PARAM_P_TECH, _sqlTech);')
if old in t:
    t = t.replace(old, new, 1)
    log.append('SafeGenerate: P_SQL = SQL, P_TECH = тех.имена')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('ФОРМА правок:', len(log))
for x in log:
    print('  - ' + x)
print('  строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

# ================= ОТЧЁТ =================
pr = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
r = io.open(pr, encoding='utf-8').read().replace('\r\n', '\n')
log2 = []

# 1) константа P_TECH
if 'C_PARAM_TECH' not in r:
    m = re.search(r'^\tC_PARAM_SQL = "[^"]*";[^\n]*$', r, re.M)
    r = r[:m.end()] + '\n\tC_PARAM_TECH = "P_TECH";   // технические имена столбцов через |' + r[m.end():]
    log2.append('C_PARAM_TECH')

# 2) убрать маркеры
for name in ('C_TECH_MARKER', 'C_NAME_MARKER'):
    if name in r:
        r = re.sub(r'\n\t' + name + r' = "[^"]*";[^\n]*', '', r, count=1)
        log2.append('удалена константа ' + name)

# 3) loadQueryDataToSheet: убрать разбор маркеров
old_parse = re.search(r'\n\t// если форма передала тех\.имена первой строкой[\s\S]*?\n\t_sqlText := sql;', r)
if old_parse:
    r = r[:old_parse.start()] + '\n\tsql := getParamText(Report, C_PARAM_SQL);\n\t_sqlText := sql;' + r[old_parse.end():]
    log2.append('loadQueryDataToSheet: разбор маркеров удалён')

# 4) executeAndDump: тех.имена из параметра отчёта
old_tech = '		techText := _techText;'
new_tech = '		techText := getParamText(Report, C_PARAM_TECH);'
if old_tech in r:
    r = r.replace(old_tech, new_tech, 1)
    log2.append('executeAndDump: techText из P_TECH')

# 5) наименования — алиасы SQL (cursorFieldName), без [NAME]
old_names = re.search(r'\n\t\t// 2-я строка — наименования столбцов\n([\s\S]*?)\n\t\tEnd For;', r)
if old_names:
    r = r[:old_names.start()] + '''
		// 2-я строка — наименования (алиасы SQL)
		For col := 1 To fieldCount Do
			writeText(1, col, cursorFieldName(cur, col - 1));
		End For;''' + r[old_names.end():]
    log2.append('executeAndDump: наименования = алиасы SQL')

# 6) убрать модульные переменные маркеров
for name in ('_techText', '_namesText'):
    if name in r:
        r = re.sub(r'\n\t' + name + r': String;', '', r, count=1)
        log2.append('удалена переменная ' + name)
# и локальные namesText/namesParts/namesCount (для наименований больше не нужны)
r = r.replace('\tfieldCount, row, col, rowCount, techCount, namesCount: Integer;\n\ttechText, namesText: String;\n\ttechParts, namesParts: Array Of String;',
              '\tfieldCount, row, col, rowCount, techCount: Integer;\n\ttechText: String;\n\ttechParts: Array Of String;', 1)

io.open(pr, 'w', encoding='utf-8', newline='').write(r.replace('\n', '\r\n'))
b2 = io.open(pr, 'rb').read()
print()
print('ОТЧЁТ правок:', len(log2))
for x in log2:
    print('  - ' + x)
print('  строк:', r.count('\n') + 1, '; SHA-256:', hashlib.sha256(b2).hexdigest())
print()
print('контроль: P_TECH форма =', t.count('P_TECH'), '; отчёт =', r.count('P_TECH'))
print('контроль: маркеры форма =', t.count('_MARKER'), '; отчёт =', r.count('_MARKER'))
