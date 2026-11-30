import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')
log = []

# ============ 1. Разобрать блок SELECT src ============
start = next(k for k, l in enumerate(lines) if 'SELECT D.*, TBL.zsiu_indv' in l)
end = next(k for k in range(start, len(lines)) if 'FROM " + nsiTable(C_NSI_DICT_PHD_LEFT)' in lines[k])
print('блок src SELECT: строки %d..%d' % (start + 1, end + 1))

name_map = []   # (alias, expr)
for l in lines[start:end]:
    m = re.search(r'"\s+([\w.]+)\s+AS\s+(\w+_name)', l)
    if m:
        name_map.append((m.group(2), m.group(1)))
print('справочных колонок:', len(name_map))

# ============ 2. Заменить блок на плейсхолдеры ============
i = 0
while i < len(lines) and not ('"    SELECT D.*, TBL.zsiu_indv' in lines[i]):
    i += 1
# конец — строка перед FROM
frm = next(k for k in range(i, len(lines)) if 'FROM " + nsiTable(C_NSI_DICT_PHD_LEFT)' in lines[k])
new_block = [
    '\t\t+ "    SELECT D.plant, D.calyear, D.zlib_indc, D.ztypeind, D.zlib_infs," + C_CRLF',
    '\t\t+ "           :ANALYTIC_D_COLUMNS" + C_CRLF',
    '\t\t+ "           :NAME_COLUMNS" + C_CRLF',
    '\t\t+ "           TBL.zsiu_indv, TBL.zvalue_sng, TBL.period, TBL.zphd_stat" + C_CRLF',
]
lines = lines[:i] + new_block + lines[frm:]
log.append('src: D.* и все _name заменены на :ANALYTIC_D_COLUMNS / :NAME_COLUMNS')
t = '\n'.join(lines)

# ============ 3. Функция nameColumnExpr со картой справочных колонок ============
if 'Function nameColumnExpr' not in t:
    body = '\n'.join('\t\tIf fld = "%s" Then\n\t\t\tReturn "%s";\n\t\tEnd If;' % (a, e) for a, e in name_map)
    func = '''
	/// <summary>Выражение колонки-наименования справочника для поля <field>_name</summary>
	Function nameColumnExpr(fld: String): String;
	Begin
''' + body + '''
		Return "";
	End Function nameColumnExpr;
'''
    m = re.search(r'\n\s*End Class\s+ANALIZ_TEP_FORM_ON_SHOW;', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена nameColumnExpr (%d справочников)' % len(name_map))

# ============ 4. Подстановка в buildSql ============
if ':ANALYTIC_D_COLUMNS' in t and 'srcNames := ' not in t:
    anchor = '\t\t_analyticTech := listTextSep(techs, "|");'
    block = anchor + '''
		// оптимизация: в src выбираем только колонки, используемые далее
		srcD := "";
		srcNames := "";
		For i := 0 To techs.Count - 1 Do
			fld := techs.Item(i) As String;
			If fld.EndsWith("_name") Then
				expr := nameColumnExpr(fld);
				If Not expr.IsEmpty Then
					srcNames := srcNames + "           " + expr + " AS " + fld + "," + C_CRLF;
				End If;
			Else
				srcD := srcD + "           D." + fld + " AS " + fld + "," + C_CRLF;
			End If;
		End For;
		sql := String.Replace(sql, ":ANALYTIC_D_COLUMNS", srcD);
		sql := String.Replace(sql, ":NAME_COLUMNS", srcNames);'''
    t = t.replace(anchor, block, 1)
    log.append('buildSql: сборка колонок src из выбранных аналитик')

# переменные
if 'srcD, srcNames' not in t:
    t = t.replace('\t\tcols, groups, techs: StringList;\n\t\trefsTech: String;',
                  '\t\tcols, groups, techs: StringList;\n\t\trefsTech: String;\n\t\tsrcD, srcNames, fld, expr: String;', 1)
    log.append('переменные srcD/srcNames/fld/expr')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
