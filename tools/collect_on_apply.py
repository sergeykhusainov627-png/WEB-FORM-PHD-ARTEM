import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
t = '\n'.join(lines)
log = []

# ---------- карта параметров ----------
map_path = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\tools\_param_combo_map.txt'
mapping = []
for line in io.open(map_path, encoding='utf-8').read().split('\n'):
    if not line.strip():
        continue
    pid, combo, attr = line.split('|')
    pid = pid.replace('C_PARAM_', '')
    if not combo:
        continue
    mapping.append((pid, combo, attr))
print('параметров для прямого чтения из комбо:', len(mapping))

# ---------- 1. новые функции ----------
if 'Function selectionValues' not in t:
    chain = '\n'.join('\t\tIf paramId = "%s" Then\n\t\t\tReturn selectionValues(%s, "%s");\n\t\tEnd If;' % (pid, combo, attr)
                      for pid, combo, attr in mapping)
    funcs = '''
	/// <summary>Значения отметки комбо по атрибуту (или ключи, если атрибут не задан)</summary>
	Function selectionValues(combo: IWebDimensionCombo; attrId: String): Variant;
	Var
		dim: IDimInstance;
		sel: IDimSelection;
		attrs: IDimAttributesInstance;
		attr: IDimAttributeInstance;
		vals: Array Of Variant;
		i, idx: Integer;
	Begin
		If IsNull(combo) Then
			Return Null;
		End If;
		sel := combo.Selection;
		If IsNull(sel) Or (sel.SelectedCount = 0) Then
			Return Null;
		End If;
		If attrId.IsEmpty Then
			Return sel.ToVariant;
		End If;
		dim := combo.DimInstance;
		If IsNull(dim) Then
			Return Null;
		End If;
		attrs := dim.Attributes;
		attr := attrs.FindById(attrId);
		If IsNull(attr) Then
			Debug.WriteLine("[АнализТЭП/форма] атрибут " + attrId + " не найден");
			Return sel.ToVariant;
		End If;
		vals := New Variant[sel.SelectedCount];
		For i := 0 To sel.SelectedCount - 1 Do
			idx := sel.Element(i);
			vals[i] := attr.Value(idx);
		End For;
		Return vals;
	End Function selectionValues;

	/// <summary>Значения параметра фильтра напрямую из отметки комбо (без обработчиков)</summary>
	Function paramValues(paramId: String): Variant;
	Begin
''' + chain + '''
		Return Null;
	End Function paramValues;

	/// <summary>Список SQL-литералов из значения (массив или скаляр); пусто -> ''</summary>
	Function literalsText(vals: Variant): String;
	Var
		arr: Array;
		i: Integer;
		res: String;
	Begin
		If IsNull(vals) Then
			Return "''";
		End If;
		Try
			If vals Is Array Then
				arr := vals As Array;
				res := "";
				For i := 0 To arr.Length - 1 Do
					If i > 0 Then
						res := res + ",";
					End If;
					res := res + quoteLiteral(arr[i] As String);
				End For;
				Return res;
			End If;
			Return quoteLiteral(vals As String);
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] literalsText: " + E.Message);
			Return "''";
		End Try;
	End Function literalsText;
'''
    m = re.search(r'\n\tFunction paramLiterals\(', t)
    t = t[:m.start()] + '\n' + funcs + t[m.start():]
    lines = t.split('\n')
    log.append('добавлены selectionValues/paramValues/literalsText')

# ---------- 2. buildSql: фильтры из комбо ----------
old_loop = '''				For i := 0 To arrNames.Length - 1 Do
					tempId := String.Trim(arrNames[i] As String);
					// диагностика: какие фильтры реально пришли из параметров
					tempText := paramText(params, tempId);
					If Not tempText.IsEmpty Then
						logRecord(C_LOG_OP_FORM, True, "", "", "фильтр " + tempId + " = " + tempText);
					End If;
					sql := String.Replace(sql, ":" + tempId, paramLiterals(params, tempId));
				End For;'''
new_loop = '''				For i := 0 To arrNames.Length - 1 Do
					tempId := String.Trim(arrNames[i] As String);
					// значения берём напрямую из отметки комбо (обработчики не нужны)
					tempText := literalsText(paramValues(tempId));
					// если из комбо пусто — пробуем параметр (например, текстовый ввод)
					If tempText = "''" Then
						tempText := paramLiterals(params, tempId);
					End If;
					If tempText <> "''" Then
						logRecord(C_LOG_OP_FORM, True, "", "", "фильтр " + tempId + " = " + tempText);
					End If;
					sql := String.Replace(sql, ":" + tempId, tempText);
				End For;'''
if old_loop in t:
    t = t.replace(old_loop, new_loop, 1)
    lines = t.split('\n')
    log.append('buildSql: фильтры читаются напрямую из отметок комбо')

# ---------- 3. обнулить обработчики ----------
n_sel = n_cb = 0
for i in range(len(lines) - 1, -1, -1):
    m = re.match(r'^\s*Sub (D_\w+OnSelectionChange);', lines[i])
    if m:
        j = i
        while j < len(lines) and not re.match(r'^\s*End Sub ' + m.group(1) + ';', lines[j]):
            j += 1
        lines[i:j + 1] = ['\tSub ' + m.group(1) + ';', '\tBegin', '\tEnd Sub ' + m.group(1) + ';']
        n_sel += 1
        continue
    m2 = re.match(r'^\s*Sub (CB_\w+OnChange);', lines[i])
    if m2:
        j = i
        while j < len(lines) and not re.match(r'^\s*End Sub ' + m2.group(1) + ';', lines[j]):
            j += 1
        lines[i:j + 1] = ['\tSub ' + m2.group(1) + ';', '\tBegin', '\tEnd Sub ' + m2.group(1) + ';']
        n_cb += 1
log.append('обнулены обработчики: D_*=%d, CB_*=%d' % (n_sel, n_cb))

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
