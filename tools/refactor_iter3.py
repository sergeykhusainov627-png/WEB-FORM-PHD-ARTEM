import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')
log = []

# ============ 1. literalsFromValue: убрать дублирование ============
m1 = re.search(r'\n\t/// <summary>[^\n]*\n\tFunction literalsText[\s\S]*?\n\tEnd Function literalsText;', t)
m2 = re.search(r'\n\t/// <summary>[^\n]*\n\tFunction paramLiterals[\s\S]*?\n\tEnd Function paramLiterals;', t)
if m1 and m2:
    new_funcs = '''
	/// <summary>SQL-литералы из значения (массив или скаляр); пусто -> ''</summary>
	Function literalsFromValue(value: Variant): String;
	Var
		arr: Array;
		i: Integer;
		res: String;
	Begin
		If IsNull(value) Then
			Return "''";
		End If;
		Try
			If value Is Array Then
				arr := value As Array;
				res := "";
				For i := 0 To arr.Length - 1 Do
					If i > 0 Then
						res := res + ",";
					End If;
					res := res + quoteLiteral(arr[i] As String);
				End For;
				Return res;
			End If;
			Return quoteLiteral(value As String);
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] literalsFromValue: " + E.Message);
			Return "''";
		End Try;
	End Function literalsFromValue;

	/// <summary>SQL-литералы из значения отметки/параметра</summary>
	Function literalsText(vals: Variant): String;
	Begin
		Return literalsFromValue(vals);
	End Function literalsText;

	/// <summary>SQL-литералы из значения параметра гиперссылки (если он есть)</summary>
	Function paramLiterals(params: IHashtable; paramId: String): String;
	Begin
		If IsNull(params) Or (Not params.Contains(paramId)) Then
			Return "''";
		End If;
		Return literalsFromValue(params.Item(paramId));
	End Function paramLiterals;
'''
    # заменяем paramLiterals (он ниже) и literalsText (выше) — сначала более поздний
    for m in sorted([m1, m2], key=lambda x: x.start(), reverse=True):
        t = t[:m.start()] + t[m.end():]
    # вставляем новый блок на место первого из них (по позиции m1)
    t = t[:m1.start()] + new_funcs + t[m1.start():]
    log.append('literalsFromValue: literalsText + paramLiterals сведены к одному разбору')

# ============ 2. extraCorrPeriods (заполняется, не читается) ============
lines = t.split('\n')
n = 0
for k in range(len(lines) - 1, -1, -1):
    if re.search(r'\bextraCorrPeriods\b', lines[k]):
        del lines[k]
        n += 1
t = '\n'.join(lines)
if n:
    log.append('удалён extraCorrPeriods (%d строк)' % n)

# ============ 3. addExtraColumn: techName явным параметром ============
m = re.search(r'\n\tSub addExtraColumn\([^\n]*\n[\s\S]*?\n\tEnd Sub addExtraColumn;', t)
if m:
    new = '''
	Sub addExtraColumn(exprs, names, techs: StringList; agg, techName, cond: String; typeId: String; alias, name, extraFilter: String);
	Var
		filterCond: String;
	Begin
		filterCond := cond + " AND ztypeind = '" + typeId + "'";
		If Not extraFilter.IsEmpty Then
			filterCond := filterCond + " AND " + extraFilter;
		End If;
		exprs.Add(agg + " FILTER (WHERE " + filterCond + ") AS """ + alias + """");
		names.Add("""" + name + """");
		techs.Add(techName);
	End Sub addExtraColumn;
'''
    t = t[:m.start()] + new + t[m.end():]
    log.append('addExtraColumn: techName явным параметром (без разбора agg)')

# обновить вызовы в addColumnsForSet
t = t.replace('''			addExtraColumn(exprs, names, techs, agg, conds.Item(i) As String, typeId,
				caption + capSuffix + " (" + typeName + ")", caption + capSuffix + " (" + typeName + ")", extraFilter);''',
'''			addExtraColumn(exprs, names, techs, agg, techNames.Item(i) As String, conds.Item(i) As String, typeId,
				caption + capSuffix + " (" + typeName + ")", caption + capSuffix + " (" + typeName + ")", extraFilter);''', 1)
t = t.replace('''				addExtraColumn(exprs, names, techs, "MAX(zphd_stat)", conds.Item(i) As String, typeId,
					caption + capSuffix + ". Статус (" + typeName + ")", caption + capSuffix + ". Статус (" + typeName + ")", extraFilter);''',
'''				addExtraColumn(exprs, names, techs, "MAX(zphd_stat)", "zphd_stat", conds.Item(i) As String, typeId,
					caption + capSuffix + ". Статус (" + typeName + ")", caption + capSuffix + ". Статус (" + typeName + ")", extraFilter);''', 1)
# addColumnsForSet: получить techName из agg один раз (в начале процедуры)
t = t.replace('''	Sub addColumnsForSet(exprs, names, techs: StringList; conds, caps: StringList; agg: String; typeId, typeName, capSuffix, extraFilter: String; hasStatus: Boolean);
	Var
		i: Integer;
		caption: String;
	Begin''',
'''	Sub addColumnsForSet(exprs, names, techs: StringList; conds, caps: StringList; agg: String; typeId, typeName, capSuffix, extraFilter: String; hasStatus: Boolean);
	Var
		i, pos: Integer;
		caption, techName: String;
		techNames: StringList;
	Begin
		// тех.имя параметра — поле из агрегата (SUM(zsiu_indv) -> zsiu_indv), один раз на набор
		techNames := New StringList.Create;
		techName := agg;
		pos := techName.IndexOf("(");
		If pos >= 0 Then
			techName := techName.SubString(pos + 1, techName.Length - pos - 2);
		End If;
		For i := 0 To caps.Count - 1 Do
			techNames.Add(techName);
		End For;''', 1)
log.append('addColumnsForSet: techName вычисляется один раз на набор')

# ============ 4. ensureList: убрать 6 блоков IsNull/Clear ============
m = re.search(r'\n\tSub buildExtraFields;[\s\S]*?\n\tEnd Sub buildExtraFields;', t)
if m:
    body = m.group(0)
    pairs = [('extraConds', 'extraCaptions'), ('extraYtdConds', 'extraYtdCaptions'), ('extraCorrConds', 'extraCorrCaptions')]
    # удалить блоки If IsNull ... End If; и Clear-строки
    body2 = re.sub(r'\n\t\tIf IsNull\((extra\w+)\) Then\n\t\t\t\1 := New StringList\.Create;\n\t\tEnd If;', '', body)
    body2 = re.sub(r'\n\t\textra\w+\.Clear;', '', body2)
    if body2 != body:
        # вставить ensureList-вызовы после Begin
        calls = ''.join('\t\tensureList(%s);\n\t\tensureList(%s);\n' % (a, b) for a, b in pairs)
        body2 = body2.replace('\tBegin\n', '\tBegin\n' + calls, 1)
        t = t.replace(body, body2, 1)
        log.append('buildExtraFields: 6 блоков инициализации -> ensureList')

# добавить ensureList
if 'Sub ensureList' not in t:
    func = '''
	/// <summary>Создаёт список при необходимости и очищает его</summary>
	Sub ensureList(Var list: StringList);
	Begin
		If IsNull(list) Then
			list := New StringList.Create;
		End If;
		list.Clear;
	End Sub ensureList;
'''
    m = re.search(r'\n\tSub buildExtraFields;', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена ensureList')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
for sym in ('extraCorrPeriods', 'literalsFromValue', 'techNames', 'ensureList'):
    print('  %-20s %d' % (sym, t.count(sym)))
