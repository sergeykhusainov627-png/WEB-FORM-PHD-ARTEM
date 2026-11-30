import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')
log = []

# ============ 0. Список чек-боксов аналитик (из CollectIfChecked) ============
controls = []
for l in lines:
    m = re.search(r'CollectIfChecked\(\s*(CB_\w+|\w+),\s*"(\w+)"\)', l)
    if m and m.group(1).startswith(('CB_', 'B_')):
        if m.group(1) not in controls:
            controls.append(m.group(1))
print('чек-боксов аналитик:', len(controls))

# ============ 1. Константа P_TECH и переменные ============
if 'C_PARAM_P_TECH' not in t:
    m = re.search(r'^(\s*)Const C_PARAM_P_SQL = "P_SQL";\s*$', t, re.M)
    t = t[:m.end()] + '\n' + m.group(1) + 'Const C_PARAM_P_TECH = "P_TECH";   // технические имена столбцов (строка через |)' + t[m.end():]
    log.append('константа C_PARAM_P_TECH')
if '_sqlTech' not in t:
    m = re.search(r'^(\s*)_sqlRowCount: Integer;\s*$', t, re.M)
    t = t[:m.end()] + '\n' + m.group(1) + '_sqlTech: String;\n' + m.group(1) + '_sqlExtraTech: String;\n' + m.group(1) + '_analyticTech: String;' + t[m.end():]
    log.append('переменные _sqlTech/_sqlExtraTech/_analyticTech')

# ============ 2. Хелперы: addDim/addSum/addDimIf/addSumIf/addDimPair/fillColumns ============
gen_calls = '\n'.join('\t\taddDimPair(cols, groups, tech, %s, "%s");' % (c, c) for c in controls)
helpers = '''
	// ================= декларативная сборка списков SELECT (по образцу WFRM_PRX_PKR_PLN) =================

	/// <summary>Колонка-измерение: SELECT (с алиасом), GROUP BY, техническое имя</summary>
	Sub addDim(cols, groups, tech: StringList; field, caption: String);
	Begin
		cols.Add(field + " AS """ + caption + """");
		groups.Add(field);
		tech.Add(field);
	End Sub addDim;

	/// <summary>Колонка-показатель: SELECT (с алиасом) и техническое имя (в GROUP BY не попадает)</summary>
	Sub addSum(cols, tech: StringList; expr, caption: String);
	Begin
		cols.Add(expr + " AS """ + caption + """");
		tech.Add(expr);
	End Sub addSum;

	/// <summary>Измерение, если чек-бокс отмечен</summary>
	Sub addDimIf(cols, groups, tech: StringList; cb: IWebCheckBox; field, caption: String);
	Begin
		If IsNull(cb) Then
			Return;
		End If;
		If Not cb.Checked Then
			Return;
		End If;
		addDim(cols, groups, tech, field, caption);
	End Sub addDimIf;

	/// <summary>Показатель, если чек-бокс отмечен</summary>
	Sub addSumIf(cols, tech: StringList; cb: IWebCheckBox; expr, caption: String);
	Begin
		If IsNull(cb) Then
			Return;
		End If;
		If Not cb.Checked Then
			Return;
		End If;
		addSum(cols, tech, expr, caption);
	End Sub addSumIf;

	/// <summary>
	/// 	Аналитика по чек-боксу: поле боковика и (при выводе кодов) пара «ключ, наименование».
	/// 	Технические поля (ZSIU_INDV_*, служебные) в вывод не попадают.
	/// </summary>
	Sub addDimPair(cols, groups, tech: StringList; cb: IWebCheckBox; controlName: String);
	Var
		field, fld: String;
	Begin
		If IsNull(cb) Then
			Return;
		End If;
		If Not cb.Checked Then
			Return;
		End If;
		fld := String.ToLower(fieldIdByControl(controlName));
		If fld.IsEmpty Then
			Return;
		End If;
		If fld.StartsWith("zsiu_indv_") Then
			Return;
		End If;
		If String.Contains(C_EXCLUDE_ANALYTICS, "," + String.ToUpper(fld) + ",") Then
			Return;
		End If;
		addDim(cols, groups, tech, fld, fld);
		If (Not IsNull(CB_DISPLAY_CODE_ANALYT)) And CB_DISPLAY_CODE_ANALYT.Checked Then
			If String.Contains(C_NAME_FIELDS, "," + fld + "_name,") Then
				addDim(cols, groups, tech, fld + "_name", fld + "_name");
			End If;
		End If;
	End Sub addDimPair;

	/// <summary>Декларативная сборка списка аналитик: cols — SELECT, groups — GROUP BY, tech — тех.имена</summary>
	Sub fillColumns(cols, groups, tech: StringList);
	Begin
''' + gen_calls + '''
	End Sub fillColumns;
'''
if 'Sub fillColumns' not in t:
    m = re.search(r'\n\s*End Class\s+ANALIZ_TEP_FORM_ON_SHOW;', t)
    t = t[:m.start()] + '\n' + helpers + t[m.start():]
    log.append('добавлены addDim/addSum/addDimIf/addSumIf/addDimPair/fillColumns (%d вызовов)' % len(controls))

# ============ 3. Шаблон: :ANALYTIC_SET -> :ANALYTIC_COLS / :ANALYTIC_GROUPS ============
old_tpl_sel = '+ "        :ANALYTIC_SET," + C_CRLF'
new_tpl_sel = '+ "        :ANALYTIC_COLS," + C_CRLF'
old_tpl_grp = '+ "        :ANALYTIC_SET," + C_CRLF'
cnt = t.count(old_tpl_sel)
if cnt == 2:
    # первая — SELECT, вторая — GROUP BY
    i1 = t.find(old_tpl_sel)
    t = t[:i1] + new_tpl_sel + t[i1 + len(old_tpl_sel):]
    i2 = t.find(old_tpl_sel)
    t = t[:i2] + '+ "        :ANALYTIC_GROUPS," + C_CRLF' + t[i2 + len(old_tpl_sel):]
    log.append('шаблон: :ANALYTIC_COLS (SELECT) и :ANALYTIC_GROUPS (GROUP BY)')

# ============ 4. buildSql: декларативная подстановка ============
old_block = re.search(r'\n\t\tTry\n\t\t\tnames := analyticSetArray;[\s\S]*?\n\t\tEnd Try;\n', t)
new_block = '''
		// декларативная сборка списков аналитик (fillColumns + addDimPair)
		cols := New StringList.Create;
		groups := New StringList.Create;
		techs := New StringList.Create;
		fillColumns(cols, groups, techs);
		If cols.Count = 0 Then
			addDim(cols, groups, techs, "zlib_indc", "zlib_indc");
			addDim(cols, groups, techs, "calyear", "calyear");
			addDim(cols, groups, techs, "plant", "plant");
		End If;
		_analyticTech := listTextSep(techs, "|");
		sql := String.Replace(sql, ":ANALYTIC_COLS", listTextSep(cols, ", "));
		sql := String.Replace(sql, ":ANALYTIC_GROUPS", listTextSep(groups, ", "));
		logRecord(C_LOG_OP_FORM, True, "", "", "ANALYTIC_COLS = " + listTextSep(cols, ", "));
'''
if old_block:
    t = t[:old_block.start()] + new_block + t[old_block.end():]
    log.append('buildSql: подстановка через fillColumns (ANALYTIC_COLS/ANALYTIC_GROUPS)')

# переменные buildSql
if 'cols, groups, techs: StringList;' not in t:
    t = t.replace('\t\tsqlLines: Array Of String;',
                  '\t\tsqlLines: Array Of String;\n\t\tcols, groups, techs: StringList;\n\t\trefsTech: String;', 1)
    log.append('переменные cols/groups/techs/refsTech в buildSql')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
