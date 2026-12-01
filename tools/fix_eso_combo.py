import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. Откат: убрать привязки combo9/10/11 и новые фильтры ============
m = re.search(r'\n\t/// <summary>\n\t/// \tПривязка справочников к комбо-фильтрам[\s\S]*?\n\tEnd Sub bindFilterCombos;', t)
if m:
    new_bind = '''
	/// <summary>
	/// 	Привязка справочника «ЭСО покуп.» к DimensionCombo1:
	/// 	SHORTCUT_TO_RDSD_SOLDTO_4 (значение — CODE), фильтр по полю боковика ZPH_EPOK.
	/// </summary>
	Sub bindFilterCombos;
	Var
		mb: IMetabase;
		baKey: Variant;
	Begin
		mb := MetabaseClass.Active;
		If IsNull(mb) Then
			Return;
		End If;
		baKey := mb.GetObjectKeyById(C_NSI_NAMESPACE_ID);
		Try
			If Not IsNull(DimensionCombo1) And IsNull(DimensionCombo1.DimInstance) Then
				DimensionCombo1.DimInstance := mb.ItemByIdNamespace(C_NSI_SHORTCUT_TO_RDSD_SOLDTO_4, baKey).Open(Null) As IDimInstance;
			End If;
		Except On E1: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] DimensionCombo1 (ЭСО покуп.): " + errText(E1));
		End Try;
	End Sub bindFilterCombos;
'''
    t = t[:m.start()] + new_bind + t[m.end():]
    log.append('bindFilterCombos: только DimensionCombo1 -> SHORTCUT_TO_RDSD_SOLDTO_4')

# ============ 2. filtersDefs: убрать ACTVTS/ZF_NUMB, добавить ZPH_EPOK ============
t = t.replace('"ACTVTS|ACTVTS|DICT;', '"', 1)
t = t.replace('"D.ZINDTXT1|ZINDTXT1|LIKE;ZF_NUMB|ZF_NUMB|FORM;"', '"D.ZINDTXT1|ZINDTXT1|LIKE;D.ZPH_EPOK|ZPH_EPOK|IN;"', 1)
log.append('filtersDefs: убраны ACTVTS/ZF_NUMB, добавлен D.ZPH_EPOK')

# ============ 3. buildFilterSql: назад к IN/DATE/LIKE + убрать dict/form функции ============
for name in ('dictFilterSql', 'formFilterSql'):
    mm = re.search(r'\n\t/// <summary>[^\n]*\n\tFunction ' + name + r'[\s\S]*?\n\tEnd Function ' + name + r';', t)
    if mm:
        t = t[:mm.start()] + t[mm.end():]
        log.append('удалена ' + name)

m2 = re.search(r'\n\t/// <summary>Декларативная сборка блока фильтров[\s\S]*?\n\tEnd Function buildFilterSql;', t)
if m2:
    new_bf = '''
	/// <summary>Декларативная сборка блока фильтров по filtersDefs (виды: IN / DATE / LIKE)</summary>
	Function buildFilterSql: String;
	Var
		defs: Array Of String;
		parts: Array Of String;
		i: Integer;
		res, entry, field, paramId, kind: String;
	Begin
		res := "";
		defs := filtersDefs.Split(";");
		For i := 0 To defs.Length - 1 Do
			entry := String.Trim(defs[i] As String);
			If entry.IsEmpty Then
				Continue;
			End If;
			parts := entry.Split("|");
			If parts.Length < 2 Then
				Continue;
			End If;
			field := parts[0] As String;
			paramId := parts[1] As String;
			kind := "IN";
			If parts.Length > 2 Then
				kind := parts[2] As String;
			End If;
			If kind = "DATE" Then
				res := res + "        AND (TO_DATE(" + field + ", 'YYYY-MM-DD')" + C_CRLF
					+ "                IN (TO_DATE(:" + paramId + ", 'YYYY-MM-DD')) OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
			Else
				If kind = "LIKE" Then
					res := res + "        AND (" + field + " ILIKE '%' || :" + paramId + " || '%' OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
				Else
					res := res + "        AND (" + field + " IN (:" + paramId + ") OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;
'''
    t = t[:m2.start()] + new_bf + t[m2.end():]
    log.append('buildFilterSql: вид IN/DATE/LIKE (без DICT/FORM)')

# ============ 4. _comboMap: ZPH_EPOK -> DimensionCombo1, вернуть ZPH_ESO2 -> D_ZPH_ESO2, убрать ACTVTS/ZF_NUMB ============
t = t.replace('\t\t_comboMap.Add("ACTVTS", DimensionCombo9);\n', '')
t = t.replace('\t\t_comboMap.Add("ZF_NUMB", DimensionCombo11);\n', '')
t = t.replace('\t\t_comboMap.Add("ZPH_ESO2", DimensionCombo1);',
              '\t\t_comboMap.Add("ZPH_ESO2", D_ZPH_ESO2);\n\t\t_comboMap.Add("ZPH_EPOK", DimensionCombo1);', 1)
log.append('_comboMap: ZPH_EPOK -> DimensionCombo1, ZPH_ESO2 возвращён на D_ZPH_ESO2')

# ============ 5. paramAttrDefs: убрать ACTVTS/ZF_NUMB, добавить ZPH_EPOK=CODE ============
t = t.replace('ACTVTS=SNAME;ZF_NUMB=ZF_NUMB;', 'ZPH_EPOK=CODE;', 1)
log.append('paramAttrDefs: убраны ACTVTS/ZF_NUMB, добавлен ZPH_EPOK=CODE')

# ============ 6. убрать C_NSI_PFORM, если не используется ============
if len(re.findall(r'\bC_NSI_PFORM\b', t)) <= 1:
    t = re.sub(r'\n\s*Const C_NSI_PFORM = "[^"]*";[^\n]*', '', t, count=1)
    log.append('удалена C_NSI_PFORM')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('ZPH_EPOK', 'ZPH_ESO2', 'ACTVTS|ACTVTS', 'ZF_NUMB|ZF_NUMB', 'C_NSI_PFORM', 'dictFilterSql', 'formFilterSql'):
    print('  %-16s %d' % (sym, t.count(sym)))
