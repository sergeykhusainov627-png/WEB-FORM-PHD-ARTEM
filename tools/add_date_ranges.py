import io, re, hashlib

FP = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(FP, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ---------- 1. объявления комбо ----------
if 'D_ZBUR_BEG_HIGH: WebDimensionCombo;' not in t:
    t = t.replace('\tD_ZBUR_END: WebDimensionCombo;\n',
                  '\tD_ZBUR_END: WebDimensionCombo;\n'
                  '\tD_ZBUR_BEG_HIGH: WebDimensionCombo;\n'
                  '\tD_ZBUR_END_HIGH: WebDimensionCombo;\n', 1)
    log.append('объявлены D_ZBUR_BEG_HIGH / D_ZBUR_END_HIGH')

# ---------- 2. константа суффикса ----------
if 'C_DATE_HIGH_SUFFIX' not in t:
    m = re.search(r'^(\s*)Const C_LINK_PARAMS|^(\s*)Const C_NSI_NAMESPACE_ID', t, re.M)
    anchor = m.group(0) if m else None
    t = t.replace(anchor, '\tConst C_DATE_HIGH_SUFFIX = "_HIGH";   // суффикс второго комбо пары дат\n' + anchor, 1)
    log.append('добавлена C_DATE_HIGH_SUFFIX')

# ---------- 3. filtersDefs: пары дат ----------
old_fd = 'D.ZBUR_BEG|ZBUR_BEG|DATE;'
new_fd = ('D.ZBUR_BEG|ZBUR_BEG|DATEPAIR;D.ZBUR_BEG_HIGH|ZBUR_BEG_HIGH|VALUE;'
          'D.ZBUR_END|ZBUR_END|DATEPAIR;D.ZBUR_END_HIGH|ZBUR_END_HIGH|VALUE;')
if old_fd in t and 'DATEPAIR' not in t:
    t = t.replace(old_fd, new_fd, 1)
    log.append('filtersDefs: ZBUR_BEG/ZBUR_END -> DATEPAIR + пары *_HIGH (VALUE)')

# ---------- 4. карта комбо ----------
if '_comboMap.Add("ZBUR_BEG_HIGH"' not in t:
    t = t.replace('\t\t_comboMap.Add("ZBUR_END", D_ZBUR_END);\n',
                  '\t\t_comboMap.Add("ZBUR_END", D_ZBUR_END);\n'
                  '\t\t_comboMap.Add("ZBUR_BEG_HIGH", D_ZBUR_BEG_HIGH);\n'
                  '\t\t_comboMap.Add("ZBUR_END_HIGH", D_ZBUR_END_HIGH);\n', 1)
    log.append('_comboMap: + ZBUR_BEG_HIGH / ZBUR_END_HIGH')

# ---------- 5. атрибуты дат ----------
if 'ZBUR_BEG=NAME' not in t:
    t = t.replace('ZBUR_BEG=;ZBUR_END=;',
                  'ZBUR_BEG=NAME;ZBUR_BEG_HIGH=NAME;ZBUR_END=NAME;ZBUR_END_HIGH=NAME;', 1)
    log.append('paramAttrDefs: ZBUR_* -> атрибут NAME (DIC_DATE_DAY)')

# ---------- 6. новые функции перед buildFilterSql ----------
if 'Function dateRangeFilterSql' not in t:
    block = '''
	/// <summary>Дата в ISO (YYYY-MM-DD): принимает 'ГГГГ-ММ-ДД' и 'ДД.ММ.ГГГГ'</summary>
	Function toIsoDate(value: String): String;
	Var
		s: String;
	Begin
		s := String.Trim(value);
		If s.Length <> 10 Then
			Return s;
		End If;
		If s.SubString(4, 1) = "-" Then
			Return s;
		End If;
		If (s.SubString(2, 1) = ".") And (s.SubString(5, 1) = ".") Then
			Return s.SubString(6, 4) + "-" + s.SubString(3, 2) + "-" + s.SubString(0, 2);
		End If;
		Return s;
	End Function toIsoDate;

	/// <summary>SQL-литералы дат (ISO) из отметки комбо</summary>
	Function dateLiteralsText(paramId: String): String;
	Var
		value: Variant;
		arr: Array;
		i: Integer;
		res: String;
	Begin
		value := paramValues(paramId);
		If IsNull(value) Then
			Return "''";
		End If;
		If value Is Array Then
			arr := value As Array;
			res := "";
			For i := 0 To arr.Length - 1 Do
				If i > 0 Then
					res := res + ",";
				End If;
				res := res + quoteLiteral(toIsoDate(arr[i] As String));
			End For;
			If res.IsEmpty Then
				Return "''";
			End If;
			Return res;
		End If;
		Return quoteLiteral(toIsoDate(value As String));
	End Function dateLiteralsText;

	/// <summary>Количество отмеченных элементов в комбо компонента</summary>
	Function comboCount(combo: IWebDimensionCombo): Integer;
	Begin
		If IsNull(combo) Or IsNull(combo.Selection) Then
			Return 0;
		End If;
		Return combo.Selection.SelectedCount;
	End Function comboCount;

	/// <summary>Количество отмеченных элементов в комбо по идентификатору параметра</summary>
	Function comboSelectionCount(paramId: String): Integer;
	Begin
		Return comboCount(comboByParam(paramId));
	End Function comboSelectionCount;

	/// <summary>Сброс отметки комбо</summary>
	Sub clearComboSelection(combo: IWebDimensionCombo);
	Var
		sel: IDimSelection;
	Begin
		If IsNull(combo) Then
			Return;
		End If;
		Try
			sel := combo.Selection;
			If IsNull(sel) Then
				Return;
			End If;
			sel.DeselectAll;
			combo.Selection := sel;
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] сброс отметки: " + errText(E));
		End Try;
	End Sub clearComboSelection;

	/// <summary>Цвет границы «ошибка ввода»</summary>
	Function borderErrorColor: IGxColor;
	Begin
		Return New GxColor.CreateARGB(255, 200, 40, 40);
	End Function borderErrorColor;

	/// <summary>Стандартный (прозрачный) цвет границы</summary>
	Function borderDefaultColor: IGxColor;
	Begin
		Return New GxColor.CreateARGB(0, 0, 0, 0);
	End Function borderDefaultColor;

	/// <summary>Подсветка комбо: True — красная рамка, False — стандартная</summary>
	Sub setComboBorder(combo: IWebDimensionCombo; hasError: Boolean);
	Begin
		If IsNull(combo) Then
			Return;
		End If;
		Try
			If hasError Then
				combo.BorderColor := borderErrorColor;
			Else
				combo.BorderColor := borderDefaultColor;
			End If;
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] BorderColor: " + errText(E));
		End Try;
	End Sub setComboBorder;

	/// <summary>
	/// 	Проверка пары дат «с / по»: допустимо одно и более значений в «с» (полное совпадение)
	/// 	либо ровно по одному значению в «с» и «по» (интервал). Иначе отметка сбрасывается,
	/// 	а рамка «с» подсвечивается красным.
	/// </summary>
	Sub normalizeDatePair(begCombo, highCombo: IWebDimensionCombo);
	Var
		cntBeg, cntHigh: Integer;
		invalid: Boolean;
	Begin
		If IsNull(begCombo) Then
			Return;
		End If;
		cntBeg := comboCount(begCombo);
		cntHigh := comboCount(highCombo);
		invalid := (cntHigh > 0) And ((cntBeg = 0) Or ((cntBeg + cntHigh) > 2));
		If invalid Then
			clearComboSelection(begCombo);
			clearComboSelection(highCombo);
			setComboBorder(begCombo, True);
			Debug.WriteLine("[АнализТЭП/форма] интервал дат: недопустимая отметка (" + cntBeg.ToString + " / " + cntHigh.ToString + ") — сброшена");
			logRecord(C_LOG_OP_FORM, False, "", "", "интервал дат: допустимо 1 значение «с» или по 1 в «с»/«по» — отметка сброшена");
		Else
			setComboBorder(begCombo, False);
		End If;
	End Sub normalizeDatePair;

	/// <summary>Условие по паре дат: только «с» — полное совпадение; по одному в «с» и «по» — интервал</summary>
	Function dateRangeFilterSql(field, paramId: String): String;
	Var
		highId: String;
		cntBeg, cntHigh: Integer;
	Begin
		highId := paramId + C_DATE_HIGH_SUFFIX;
		cntBeg := comboSelectionCount(paramId);
		cntHigh := comboSelectionCount(highId);
		If cntBeg = 0 Then
			Return "";
		End If;
		If cntHigh = 0 Then
			Return "        AND " + field + " IN (:" + paramId + ")" + C_CRLF;
		End If;
		Return "        AND (" + field + " BETWEEN :" + paramId + " AND :" + highId + ")" + C_CRLF;
	End Function dateRangeFilterSql;
'''
    t = t.replace('\tFunction buildFilterSql: String;', block.lstrip('\n') + '\n\tFunction buildFilterSql: String;', 1)
    log.append('добавлены toIsoDate / dateLiteralsText / comboCount / clearComboSelection / setComboBorder / normalizeDatePair / dateRangeFilterSql')

# ---------- 7. buildFilterSql: ветки VALUE и DATEPAIR ----------
if 'kind = "DATEPAIR"' not in t:
    t = t.replace('\t\t\tIf kind = "GROUP" Then',
                  '\t\t\tIf kind = "VALUE" Then\n'
                  '\t\t\t\tContinue;\n'
                  '\t\t\tEnd If;\n'
                  '\t\t\tIf kind = "DATEPAIR" Then\n'
                  '\t\t\t\tres := res + dateRangeFilterSql(field, paramId);\n'
                  '\t\t\tElse\n'
                  '\t\t\tIf kind = "GROUP" Then', 1)
    t = t.replace('\n\t\tEnd For;\n\t\tReturn res;\n\tEnd Function buildFilterSql;',
                  '\n\t\t\tEnd If;\n\t\tEnd For;\n\t\tReturn res;\n\tEnd Function buildFilterSql;', 1)
    log.append('buildFilterSql: ветки VALUE (пропуск) и DATEPAIR')

# ---------- 8. переменная tempKind ----------
if 'tempKind' not in t:
    t = t.replace('\t\tsql, tempId, tempText, refCols: String;',
                  '\t\tsql, tempId, tempText, tempKind, refCols: String;', 1)
    log.append('buildSql: добавлена переменная tempKind')

# ---------- 9. цикл подстановки: даты в ISO ----------
old_loop = '''			tempId := parts[1] As String;
			tempText := literalsText(paramValues(tempId));'''
new_loop = '''			tempId := parts[1] As String;
			tempKind := "IN";
			If parts.Length > 2 Then
				tempKind := parts[2] As String;
			End If;
			If (tempKind = "DATEPAIR") Or (tempKind = "VALUE") Then
				tempText := dateLiteralsText(tempId);
			Else
				tempText := literalsText(paramValues(tempId));
			End If;'''
if old_loop in t and 'dateLiteralsText(tempId)' not in t:
    t = t.replace(old_loop, new_loop, 1)
    log.append('цикл подстановки: даты через dateLiteralsText (ISO)')

# ---------- 10. проверка пар дат в общей процедуре сбора ----------
if 'normalizeDatePair(D_ZBUR_BEG' not in t:
    t = t.replace('\tSub RefreshFieldList;\n\tBegin\n\t\tinitialization;\n',
                  '\tSub RefreshFieldList;\n\tBegin\n\t\tinitialization;\n'
                  '\t\t// пары дат «с / по»: валидация отметки и подсветка неверного ввода\n'
                  '\t\tnormalizeDatePair(D_ZBUR_BEG, D_ZBUR_BEG_HIGH);\n'
                  '\t\tnormalizeDatePair(D_ZBUR_END, D_ZBUR_END_HIGH);\n', 1)
    log.append('RefreshFieldList: вызов normalizeDatePair для пар дат')

# ---------- 11. подсчёт оставшихся двоеточий без учёта ::тип ----------
old_cnt = '\t\t\tleftParamCount := sql.Length - String.Replace(sql, ":", "").Length;'
new_cnt = '\t\t\tleftParamCount := String.Replace(sql, "::", "").Length - String.Replace(String.Replace(sql, "::", ""), ":", "").Length;'
if old_cnt in t:
    t = t.replace(old_cnt, new_cnt, 1)
    log.append('контроль двоеточий: не считает приведения ::тип')

io.open(FP, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(FP, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
