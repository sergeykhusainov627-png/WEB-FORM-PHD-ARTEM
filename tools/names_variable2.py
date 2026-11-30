import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ================= 1. buildSql: names-список =================
if 'fillColumns(cols, groups, techs, names);' not in t:
    t = t.replace('''		cols := New StringList.Create;
		groups := New StringList.Create;
		techs := New StringList.Create;
		fillColumns(cols, groups, techs);''',
'''		cols := New StringList.Create;
		groups := New StringList.Create;
		techs := New StringList.Create;
		names := New StringList.Create;
		fillColumns(cols, groups, techs, names);''', 1)
    log.append('buildSql: создан names и вызов fillColumns с ним')
if '_analyticNames := listTextSep(names, "|");' not in t:
    t = t.replace('\t\t_analyticTech := listTextSep(techs, "|");',
                  '\t\t_analyticTech := listTextSep(techs, "|");\n\t\t_analyticNames := listTextSep(names, "|");', 1)
    log.append('buildSql: _analyticNames')
# fallback без аналитик: добавить names
t = t.replace('''		If cols.Count = 0 Then
			addDim(cols, groups, techs, "zlib_indc", "zlib_indc");
			addDim(cols, groups, techs, "calyear", "calyear");
			addDim(cols, groups, techs, "plant", "plant");
		End If;''',
'''		If cols.Count = 0 Then
			addDim(cols, groups, techs, names, "zlib_indc", "Код показателя");
			addDim(cols, groups, techs, names, "calyear", "Год");
			addDim(cols, groups, techs, names, "plant", "СП");
		End If;''', 1)
# переменная names в buildSql
if 'cols, groups, techs: StringList;' in t and 'names: StringList;' not in t.split('Function buildSql')[1][:600]:
    t = t.replace('\t\tcols, groups, techs: StringList;\n\t\trefsTech: String;',
                  '\t\tcols, groups, techs, names: StringList;\n\t\trefsTech: String;\n\t\trefsNames, extraCaps: String;', 1)
    log.append('buildSql: переменные names/refsNames/extraCaps')

# ================= 2. buildExtraFields: _sqlExtraCaptions =================
if '_sqlExtraCaptions :=' not in t:
    t = t.replace('\t\t_sqlExtraTech := listTextSep(techs, "|");',
                  '\t\t_sqlExtraTech := listTextSep(techs, "|");\n\t\t_sqlExtraCaptions := String.Replace(listTextSep(names, "|"), """", "");', 1)
    log.append('buildExtraFields: _sqlExtraCaptions')

# ================= 3. refsNames + _sqlNames в buildSql =================
if 'refsNames := "";' not in t:
    t = t.replace('\t\trefCols := "";\n\t\trefsTech := "";',
                  '\t\trefCols := "";\n\t\trefsTech := "";\n\t\trefsNames := "";', 1)
    t = t.replace('''			refsTech := refsTech + "|ACTVTS";''', '''			refsTech := refsTech + "|ACTVTS";
			refsNames := refsNames + "|Код вида деятельности";''', 1)
    t = t.replace('''			refsTech := refsTech + "|SNAME";''', '''			refsTech := refsTech + "|SNAME";
			refsNames := refsNames + "|Наименование вида деятельности";''', 1)
    t = t.replace('''			refsTech := refsTech + "|forms_text";''', '''			refsTech := refsTech + "|forms_text";
			refsNames := refsNames + "|Формы ТЭП СНГ";''', 1)
    log.append('refsNames: наименования справочных колонок')

# _sqlNames: после _sqlTech
if '_sqlNames := ' not in t:
    anchor = '\t\tsql := String.Replace(sql, ":REF_COLUMNS", refCols);'
    block = anchor + '''

		// Наименования всех столбцов результата (вторая строка листа)
		_sqlNames := _analyticNames;
		If Not refsNames.IsEmpty Then
			_sqlNames := _sqlNames + refsNames;
		End If;
		If Not _sqlExtraCaptions.IsEmpty Then
			If Not _sqlNames.IsEmpty Then
				_sqlNames := _sqlNames + "|";
			End If;
			_sqlNames := _sqlNames + _sqlExtraCaptions;
		End If;'''
    t = t.replace(anchor, block, 1)
    log.append('сборка _sqlNames')

# ================= 4. SafeGenerate: [NAME] в P_SQL =================
old = 'Hyperlink.SetParamValue(C_PARAM_P_SQL, C_TECH_MARKER + _sqlTech + C_CRLF + sql);'
new = 'Hyperlink.SetParamValue(C_PARAM_P_SQL, C_TECH_MARKER + _sqlTech + C_CRLF + C_NAME_MARKER + _sqlNames + C_CRLF + sql);'
if old in t:
    t = t.replace(old, new, 1)
    log.append('SafeGenerate: [TECH] + [NAME] + SQL')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
