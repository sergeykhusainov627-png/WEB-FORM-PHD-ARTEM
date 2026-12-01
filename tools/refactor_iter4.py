import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')
log = []

# разобрать текущую цепочку paramValues
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Function paramValues', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function paramValues', lines[k]))
chain = '\n'.join(lines[i:j + 1])
pairs = re.findall(r'If paramId = "(\w+)" Then\s*\n\s*Return selectionValues\((D_\w+), "(\w*)"\);', chain)
print('пар paramId -> (combo, attr):', len(pairs))

# собрать карту combo и строку attr
combo_adds = '\n'.join('\t\t_comboMap.Add("%s", %s);' % (pid, combo) for pid, combo, attr in pairs)
attr_defs = ';'.join('%s=%s' % (pid, attr) for pid, combo, attr in pairs) + ';'
chunks = [attr_defs[k:k + 90] for k in range(0, len(attr_defs), 90)]
attr_expr = '\n'.join('\t\t+ "%s"' % c for c in chunks)

new_funcs = '''	/// <summary>Карта «параметр фильтра = атрибут отметки» (через ;)</summary>
	Function paramAttrDefs: String;
	Begin
		Return ""
''' + attr_expr + ''';
	End Function paramAttrDefs;

	/// <summary>Карта «параметр фильтра = комбо» (строится один раз)</summary>
	Function comboMap: IHashtable;
	Begin
		If Not IsNull(_comboMap) Then
			Return _comboMap;
		End If;
		_comboMap := New Hashtable.Create;
''' + combo_adds + '''
		Return _comboMap;
	End Function comboMap;

	/// <summary>Комбо по идентификатору параметра фильтра</summary>
	Function comboByParam(paramId: String): IWebDimensionCombo;
	Var
		m: IHashtable;
	Begin
		m := comboMap;
		If IsNull(m) Or (Not m.ContainsKey(paramId)) Then
			Return Null;
		End If;
		Try
			Return m.Item(paramId) As IWebDimensionCombo;
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] comboByParam(" + paramId + "): " + E.Message);
			Return Null;
		End Try;
	End Function comboByParam;

	/// <summary>Атрибут отметки для параметра фильтра</summary>
	Function paramAttr(paramId: String): String;
	Var
		defs: Array Of String;
		kv: Array Of String;
		i: Integer;
	Begin
		defs := paramAttrDefs.Split(";");
		For i := 0 To defs.Length - 1 Do
			kv := (defs[i] As String).Split("=");
			If (kv.Length = 2) And (kv[0] = paramId) Then
				Return kv[1] As String;
			End If;
		End For;
		Return "";
	End Function paramAttr;

	/// <summary>Значения параметра фильтра из отметки комбо</summary>
	Function paramValues(paramId: String): Variant;
	Var
		combo: IWebDimensionCombo;
	Begin
		combo := comboByParam(paramId);
		If IsNull(combo) Then
			Return Null;
		End If;
		Return selectionValues(combo, paramAttr(paramId));
	End Function paramValues;
'''

lines[i:j + 1] = new_funcs.split('\n')
t = '\n'.join(lines)

# переменная _comboMap
if '_comboMap' not in t.split('Class ')[1][:3000]:
    m = re.search(r'\n(\s*)_joinTexts: IHashtable;\n', t)
    if m:
        t = t.replace(m.group(0), m.group(0) + m.group(1) + '// карта «параметр фильтра = комбо»\n' + m.group(1) + '_comboMap: IHashtable;\n', 1)
        log.append('добавлена _comboMap')

# extraCaps (объявлен, не используется)
if 'extraCaps' in t:
    t = re.sub(r'\n\t\textraCaps: String;', '', t, count=1)
    t = re.sub(r'\n\t\trefsTech: String;\n', '\n\t\trefsTech: String;\n', t)
    log.append('убран неиспользуемый extraCaps')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
for sym in ('_comboMap', 'comboByParam', 'paramAttr', 'paramValues', 'extraCaps'):
    print('  %-16s %d' % (sym, t.count(sym)))
