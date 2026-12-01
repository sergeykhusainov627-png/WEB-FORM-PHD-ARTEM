import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')
log = []

# ============ 1. nameColumnExpr -> хэш-таблица ============
i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Function nameColumnExpr\b', l)), None)
if i is not None:
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function nameColumnExpr;', lines[k]))
    body = lines[i:j + 1]
    pairs = re.findall(r'If fld = "([^"]+)" Then\s*\n\s*Return "([^"]+)";', '\n'.join(body))
    print('nameColumnExpr: разобрано пар', len(pairs))
    if pairs and len(pairs) >= 30:
        adds = '\n'.join('\t\t_nameExprs.Add("%s", "%s");' % (a, e) for a, e in pairs)
        new = '''
	/// <summary>Карта «поле_наименование» -> выражение справочника (строится один раз)</summary>
	Function nameExprsMap: IHashtable;
	Begin
		If Not IsNull(_nameExprs) Then
			Return _nameExprs;
		End If;
		_nameExprs := New Hashtable.Create;
''' + adds + '''
		Return _nameExprs;
	End Function nameExprsMap;

	/// <summary>Выражение колонки-наименования справочника для поля <field>_name</summary>
	Function nameColumnExpr(fld: String): String;
	Begin
		If IsNull(fld) Or fld.IsEmpty Then
			Return "";
		End If;
		If Not nameExprsMap.ContainsKey(fld) Then
			Return "";
		End If;
		Return nameExprsMap.Item(fld) As String;
	End Function nameColumnExpr;
'''
        s = i
        while s > 0 and re.match(r'^\s*///', lines[s - 1]):
            s -= 1
        lines[s:j + 1] = new.split('\n')
        log.append('nameColumnExpr: 35 If -> хэш-таблица')

# ============ 2. dictJoinText -> хэш-таблица ============
i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Function dictJoinText\b', l)), None)
if i is not None:
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function dictJoinText;', lines[k]))
    body = '\n'.join(lines[i:j + 1])
    # пары: If alias = "x" Then Return <expr>;
    pairs = re.findall(r'If alias = "(\w+)" Then\n\t\t\tReturn (.+?);\n\t\tEnd If;', body)
    print('dictJoinText: разобрано пар', len(pairs))
    if pairs and len(pairs) >= 30:
        adds = '\n'.join('\t\t_joinTexts.Add("%s", %s);' % (a, e) for a, e in pairs)
        new = '''
	/// <summary>Карта «псевдоним справочника» -> текст LEFT JOIN (строится один раз)</summary>
	Function joinTextsMap: IHashtable;
	Begin
		If Not IsNull(_joinTexts) Then
			Return _joinTexts;
		End If;
		_joinTexts := New Hashtable.Create;
''' + adds + '''
		Return _joinTexts;
	End Function joinTextsMap;

	/// <summary>Текст LEFT JOIN справочника по псевдониму (только нужные соединения)</summary>
	Function dictJoinText(alias: String): String;
	Begin
		If IsNull(alias) Or alias.IsEmpty Then
			Return "";
		End If;
		If Not joinTextsMap.ContainsKey(alias) Then
			Return "";
		End If;
		Return joinTextsMap.Item(alias) As String;
	End Function dictJoinText;
'''
        s = i
        while s > 0 and re.match(r'^\s*///', lines[s - 1]):
            s -= 1
        lines[s:j + 1] = new.split('\n')
        log.append('dictJoinText: 41 If -> хэш-таблица')

# ============ 3. isSrcBaseField -> одна проверка ============
i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Function isSrcBaseField\b', l)), None)
if i is not None:
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function isSrcBaseField;', lines[k]))
    new = '''
	/// <summary>Базовые поля src (выбираются отдельно — не дублировать из аналитик)</summary>
	Function isSrcBaseField(fld: String): Boolean;
	Begin
		If IsNull(fld) Or fld.IsEmpty Then
			Return False;
		End If;
		Return String.Contains(",plant,calyear,zlib_indc,ztypeind,zlib_infs,", "," + String.ToLower(fld) + ",");
	End Function isSrcBaseField;
'''
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    lines[s:j + 1] = new.split('\n')
    log.append('isSrcBaseField: 5 If -> одна проверка Contains')

# ============ 4. обработчики выбора -> общий helper ============
# helper
if 'Sub selChanged' not in '\n'.join(lines):
    helper = '''
	/// <summary>Общий обработчик смены отметки: отметка -> параметр гиперссылки и отчёта</summary>
	Sub selChanged(paramId: String; combo: IWebDimensionCombo; attrId: String);
	Begin
		If IsNull(combo) Then
			Return;
		End If;
		UpdateOpenDefHlinkFromSelection(paramId, combo.Selection, attrId);
		Hyperlink.SetParamValueFromSelection(paramId, combo.Selection, attrId);
	End Sub selChanged;
'''
    k = next(k for k, l in enumerate(lines) if re.match(r'^\s*Sub D_PLANTOnSelectionChange', l))
    lines[k:k] = helper.split('\n')
    log.append('добавлен selChanged')

# заменяем тела обработчиков (кроме D_ZLIB_INFS — там своя логика)
handler_pairs = {
    'D_CALYEAROnSelectionChange': ('CALYEAR', 'D_CALYEAR', 'NAME'),
    'D_PLANTOnSelectionChange': ('PLANT', 'D_PLANT', 'CODE'),
    'D_ZLIB_INDCOnSelectionChange': ('ZLIB_INDC', 'D_ZLIB_INDC', 'CODE'),
    'D_ZTYPEINDOnSelectionChange': ('ZTYPEIND', 'D_ZTYPEIND', 'ID'),
    'D_ZPHD_STATOnSelectionChange': ('ZPHD_STAT', 'D_ZPHD_STAT', 'ZPHD_STAT'),
    'D_VENDOROnSelectionChange': ('VENDOR', 'D_VENDOR', 'VENDOR'),
    'D_SOLD_TOOnSelectionChange': ('SOLD_TO', 'D_SOLD_TO', 'CODE'),
    'D_ZHRGRPMOOnSelectionChange': ('ZHRGRPMO', 'D_ZHRGRPMO', 'ZHRGRPMO'),
    'D_PROFIT_CTROnSelectionChange': ('PROFIT_CTR', 'D_PROFIT_CTR', 'PROFIT_CTR'),
    'D_COSTCENTEROnSelectionChange': ('COSTCENTER', 'D_COSTCENTER', 'COSTCENTER'),
    'D_ZORGUNITOnSelectionChange': ('ZORGUNIT', 'D_ZORGUNIT', 'ZORGU'),
    'D_ZPH_USR2OnSelectionChange': ('ZPH_USR2', 'D_ZPH_USR2', 'ZPH_USR2'),
    'D_ACTTYPEOnSelectionChange': ('ACTTYPE', 'D_ACTTYPE', 'ACTTYPE'),
    'D_ZEQUIOnSelectionChange': ('ZEQUI', 'D_ZEQUI', 'ZEQUI'),
    'D_ZCLSVOBOROnSelectionChange': ('ZCLSVOBOR', 'D_ZCLSVOBOR', 'ZCLSVOBOR'),
    'D_MATERIALOnSelectionChange': ('MATERIAL', 'D_MATERIAL', 'MATERIAL'),
    'D_ZFUNC_LOCOnSelectionChange': ('ZFUNC_LOC', 'D_ZFUNC_LOC', 'ZFUNC_LOC'),
    'D_ZSIU_FLDOnSelectionChange': ('ZSIU_FLD', 'D_ZSIU_FLD', 'ZSIU_FLD'),
    'D_POSIDOnSelectionChange': ('POSID', 'D_POSID', 'POSID'),
    'D_PERIOD_TYPEOnSelectionChange': ('PERIOD_TYPE', 'D_PERIOD_TYPE', 'ID'),
}
n = 0
for name, (pid, combo, attr) in handler_pairs.items():
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Sub ' + name + r';', l)), None)
    if i is None:
        continue
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Sub ' + name + r';', lines[k]))
    new = [
        '\tSub ' + name + ';',
        '\tBegin',
        '\t\tselChanged("' + pid + '", ' + combo + ', "' + attr + '");',
        '\tEnd Sub ' + name + ';',
    ]
    lines[i:j + 1] = new
    n += 1
log.append('обработчики выбора: упрощено %d' % n)

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
