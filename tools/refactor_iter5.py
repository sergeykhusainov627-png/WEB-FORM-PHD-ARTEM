import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALYSIS_TEP_COPY_FOR_DEV.fore'
p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. _attrMap: без парсинга строки на каждый вызов ============
if '_attrMap' not in t:
    # объявление
    m = re.search(r'\n(\s*)_comboMap: IHashtable;\n', t)
    t = t.replace(m.group(0), m.group(0) + m.group(1) + '_attrMap: IHashtable;\n', 1)
    # построение карты из paramAttrDefs
    m2 = re.search(r'\n\tFunction paramAttr\(paramId: String\): String;[\s\S]*?\n\tEnd Function paramAttr;', t)
    new_attr = '''
	/// <summary>Карта «параметр фильтра = атрибут отметки» (строится один раз из paramAttrDefs)</summary>
	Function attrMap: IHashtable;
	Var
		defs: Array Of String;
		kv: Array Of String;
		i: Integer;
	Begin
		If Not IsNull(_attrMap) Then
			Return _attrMap;
		End If;
		_attrMap := New Hashtable.Create;
		defs := paramAttrDefs.Split(";");
		For i := 0 To defs.Length - 1 Do
			kv := (defs[i] As String).Split("=");
			If kv.Length = 2 Then
				_attrMap.Add(kv[0] As String, kv[1] As String);
			End If;
		End For;
		Return _attrMap;
	End Function attrMap;

	/// <summary>Атрибут отметки для параметра фильтра</summary>
	Function paramAttr(paramId: String): String;
	Begin
		If IsNull(paramId) Or paramId.IsEmpty Then
			Return "";
		End If;
		If Not attrMap.ContainsKey(paramId) Then
			Return "";
		End If;
		Return attrMap.Item(paramId) As String;
	End Function paramAttr;
'''
    t = t[:m2.start()] + new_attr + t[m2.end():]
    log.append('paramAttr: разбор строки на каждый вызов -> кэш _attrMap')

# ============ 2. errText / logErrText — один источник ============
m3 = re.search(r'\n\tFunction logErrText\(E: Exception\): String;[\s\S]*?\n\tEnd Function logErrText;', t)
if m3 and 'Return "ОШИБКА: " + errText(E);' not in t:
    new_log = '''
	/// <summary>Текст ошибки для журнала (на базе errText)</summary>
	Function logErrText(E: Exception): String;
	Begin
		Return "ОШИБКА: " + errText(E);
	End Function logErrText;'''
    t = t[:m3.start()] + new_log + t[m3.end():]
    log.append('logErrText теперь через errText')

# errText: защита от Null + формат как был
m4 = re.search(r'\nFunction errText\(E: Exception\): String;\n[\s\S]*?\nEnd Function errText;', t)
if m4:
    new_err = '''
	/// <summary>Текст ошибки: сообщение + источник + строка</summary>
	Function errText(E: Exception): String;
	Begin
		If IsNull(E) Then
			Return "ОШИБКА без описания";
		End If;
		Return E.Message + " [" + E.Source + ", строка " + E.Line.ToString + "]";
	End Function errText;'''
    t = t[:m4.start()] + new_err + t[m4.end():]
    log.append('errText: добавлена защита от Null')

# ============ 3. мёртвые переменные buildSql: text, arrNames ============
t = t.replace('\t\tsql, text, tempId, tempText, refCols: String;', '\t\tsql, tempId, tempText, refCols: String;', 1)
t = t.replace('\t\tarrNames: Array Of String;\n', '', 1)
log.append('buildSql: убраны мёртвые text, arrNames')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
for sym in ('_attrMap', 'attrMap', 'paramAttr', 'logErrText', 'errText'):
    print('  %-14s %d' % (sym, t.count(sym)))
