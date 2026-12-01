import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ================= A. InitOutputFieldIds -> Function fieldMapDefs + цикл =================
m = re.search(r'\n\tSub InitOutputFieldIds;[\s\S]*?\n\tEnd Sub InitOutputFieldIds;', t)
if m:
    body = m.group(0)
    pairs = re.findall(r'_fieldIds\.Add\("([^"]+)",\s*"([^"]+)"\);', body)
    print('пар _fieldIds:', len(pairs))
    chunks = [';'.join('%s=%s' % (a, b) for a, b in pairs[i:i + 4]) + ';' for i in range(0, len(pairs), 4)]
    body_expr = '\n'.join('\t\t+ "%s"' % c for c in chunks)
    new = '''	/// <summary>Декларативная карта «чек-бокс = поле» (89 пар)</summary>
	Function fieldMapDefs: String;
	Begin
		Return ""
''' + body_expr + ''';
	End Function fieldMapDefs;

	Sub InitOutputFieldIds;
	Var
		defs: Array Of String;
		kv: Array Of String;
		i: Integer;
	Begin
		If Not IsNull(_fieldIds) Then
			Return;
		End If;
		_fieldIds := New Hashtable.Create;
		defs := fieldMapDefs.Split(";");
		For i := 0 To defs.Length - 1 Do
			kv := (defs[i] As String).Split("=");
			If kv.Length = 2 Then
				_fieldIds.Add(kv[0] As String, kv[1] As String);
			End If;
		End For;
	End Sub InitOutputFieldIds;
'''
    t = t[:m.start()] + '\n' + new + t[m.end():]
    log.append('InitOutputFieldIds: %d Add -> карта fieldMapDefs + цикл' % len(pairs))

# ================= B. addExtraForType -> addColumnsForSet =================
m = re.search(r'\n\tSub addExtraForType\([\s\S]*?\n\tEnd Sub addExtraForType;', t)
if m:
    new = '''
	/// <summary>Колонки одного набора (период / с начала года / корректировки) по типу данных</summary>
	Sub addColumnsForSet(exprs, names, techs: StringList; conds, caps: StringList; agg: String; typeId, typeName, capSuffix, extraFilter: String; hasStatus: Boolean);
	Var
		i: Integer;
		caption: String;
	Begin
		For i := 0 To caps.Count - 1 Do
			caption := caps.Item(i) As String;
			addExtraColumn(exprs, names, techs, agg, conds.Item(i) As String, typeId,
				caption + capSuffix + " (" + typeName + ")", caption + capSuffix + " (" + typeName + ")", extraFilter);
			If hasStatus Then
				addExtraColumn(exprs, names, techs, "MAX(zphd_stat)", conds.Item(i) As String, typeId,
					caption + capSuffix + ". Статус (" + typeName + ")", caption + capSuffix + ". Статус (" + typeName + ")", extraFilter);
			End If;
		End For;
	End Sub addColumnsForSet;

	Sub addExtraForType(exprs: StringList; names: StringList; techs: StringList; typeId: String; typeName: String; hasStatus: Boolean);
	Begin
		// 1) за период: ZSIU_INDV
		addColumnsForSet(exprs, names, techs, extraConds, extraCaptions, "SUM(zsiu_indv)", typeId, typeName, "", "", hasStatus);
		// 2) с начала года: ZVALUE_SNG
		addColumnsForSet(exprs, names, techs, extraYtdConds, extraYtdCaptions, "SUM(zvalue_sng)", typeId, typeName, ". С нач.года", "", hasStatus);
		// 3) корректировки: ZSIU_INDV с ZLIB_INFS = 'KOROUND'
		addColumnsForSet(exprs, names, techs, extraCorrConds, extraCorrCaptions, "SUM(zsiu_indv)", typeId, typeName, " (Коррект.)", "zlib_infs = 'KOROUND'", hasStatus);
	End Sub addExtraForType;
'''
    t = t[:m.start()] + '\n' + new + t[m.end():]
    log.append('addExtraForType: 3 цикла -> addColumnsForSet')

# ================= C1. объединить циклы srcD/srcNames/joins =================
m1 = re.search(r'\n\t\tsrcD := "";\n\t\tsrcNames := "";\n\t\tFor i := 0 To techs\.Count - 1 Do\n[\s\S]*?\n\t\tEnd For;\n\t\tsql := String\.Replace\(sql, ":ANALYTIC_D_COLUMNS", srcD\);\n\t\tsql := String\.Replace\(sql, ":NAME_COLUMNS", srcNames\);\n\t\t// [^\n]*\n\t\tjoins := "";\n\t\tusedAliases := New StringList\.Create;\n\t\tFor i := 0 To techs\.Count - 1 Do\n[\s\S]*?\n\t\tEnd For;\n\t\tsql := String\.Replace\(sql, ":DICT_JOINS", joins\);', t)
if m1:
    new_loop = '''
		// один проход по выбранным аналитикам: колонки src, пары наименований и нужные соединения
		srcD := "";
		srcNames := "";
		joins := "";
		usedAliases := New StringList.Create;
		For i := 0 To techs.Count - 1 Do
			fld := techs.Item(i) As String;
			If fld.EndsWith("_name") Then
				expr := nameColumnExpr(fld);
				If Not expr.IsEmpty Then
					srcNames := srcNames + "           " + expr + " AS " + fld + "," + C_CRLF;
					pos := expr.IndexOf(".");
					If pos > 0 Then
						alias := expr.SubString(0, pos);
						If usedAliases.IndexOf(alias) < 0 Then
							usedAliases.Add(alias);
							joins := joins + dictJoinText(alias);
						End If;
					End If;
				End If;
			Else
				If Not isSrcBaseField(fld) Then
					srcD := srcD + "           D." + fld + " AS " + fld + "," + C_CRLF;
				End If;
			End If;
		End For;'''
    t = t[:m1.start()] + new_loop + t[m1.end():]
    log.append('buildSql: два цикла по techs объединены в один')

# ================= C2. applyReplacements + hashtable =================
# убрать отдельные Replace-строки
for ph in ('ANALYTIC_D_COLUMNS', 'NAME_COLUMNS', 'DICT_JOINS', 'FORMS_AGG_CTE',
           'ANALYTIC_COLS', 'ANALYTIC_GROUPS', 'EXTRA_FIELDS', 'REF_COLUMNS', 'P_STATUS'):
    t = re.sub(r'\n\t\tsql := String\.Replace\(sql, ":' + ph + r'", [^\n]*\);', '', t, count=1)
# вставить блок подстановок перед фильтрами
anchor = '\t\t// фильтры: единый декларативный список (filtersDefs) — и для SQL, и для значений'
if anchor in t and 'applyReplacements(sql, repl)' not in t:
    block = '''		// все подстановки — через одну карту (порядок не важен)
		repl := New Hashtable.Create;
		repl.Add("ANALYTIC_D_COLUMNS", srcD);
		repl.Add("NAME_COLUMNS", srcNames);
		repl.Add("DICT_JOINS", joins);
		repl.Add("FORMS_AGG_CTE", formsCte);
		repl.Add("ANALYTIC_COLS", listTextSep(cols, ", "));
		repl.Add("ANALYTIC_GROUPS", listTextSep(groups, ", "));
		repl.Add("EXTRA_FIELDS", _sqlExtraFields);
		repl.Add("REF_COLUMNS", refCols);
		repl.Add("P_STATUS", "'" + _sqlStatus + "'");
		repl.Add("FILTERS", buildFilterSql);
		applyReplacements(sql, repl);
''' + anchor
    t = t.replace(anchor, block, 1)
    log.append('buildSql: 9 String.Replace -> applyReplacements(sql, repl)')

# добавить applyReplacements
if 'Sub applyReplacements' not in t:
    func = '''
	/// <summary>Подстановка всех плейсхолдеров :МЕТКА из карты</summary>
	Sub applyReplacements(Var sql: String; repl: IHashtable);
	Var
		key: Variant;
	Begin
		If IsNull(repl) Or IsNull(sql) Then
			Return;
		End If;
		For Each key In repl.Keys Do
			sql := String.Replace(sql, ":" + (key As String), repl.Item(key) As String);
		End For;
	End Sub applyReplacements;
'''
    m = re.search(r'\n\tFunction buildFilterSql', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена applyReplacements')

# переменная repl в buildSql
if 'repl: IHashtable;' not in t:
    t = t.replace('\t\tparams: IHashtable;', '\t\tparams, repl: IHashtable;', 1)
    log.append('переменная repl в buildSql')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
