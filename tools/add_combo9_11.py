import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. bindFilterCombos: добавить combo9 и combo11 ============
m = re.search(r'\n\t/// <summary>\n\t/// \tПривязка справочника «ЭСО покуп\.[\s\S]*?\n\tEnd Sub bindFilterCombos;', t)
if not m:
    m = re.search(r'\n\tSub bindFilterCombos;[\s\S]*?\n\tEnd Sub bindFilterCombos;', t)
new_bind = '''
	/// <summary>
	/// 	Привязка справочников к комбо-фильтрам (по документам ТТ «Анализ и выгрузка данных ТЭП»):
	/// 	DimensionCombo1  — ЭСО покуп.      → SHORTCUT_TO_RDSD_SOLDTO_4 (ключ CODE), поле ZPH_EPOK
	/// 	DimensionCombo9  — Вид деятельности → RDSD_ACTVTS (значение SNAME) через RDSD_INDS.ACTVTS
	/// 	DimensionCombo11 — Формы отчётов    → PFORM (номер формы ZF_NUMB в TBL_ZIDNFORM)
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
		Try
			If Not IsNull(DimensionCombo9) And IsNull(DimensionCombo9.DimInstance) Then
				DimensionCombo9.DimInstance := mb.ItemByIdNamespace(C_NSI_RDSD_ACTVTS, baKey).Open(Null) As IDimInstance;
			End If;
		Except On E2: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] DimensionCombo9 (Вид деятельности): " + errText(E2));
		End Try;
		Try
			If Not IsNull(DimensionCombo11) And IsNull(DimensionCombo11.DimInstance) Then
				DimensionCombo11.DimInstance := mb.ItemByIdNamespace(C_NSI_PFORM, baKey).Open(Null) As IDimInstance;
			End If;
		Except On E3: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] DimensionCombo11 (Формы отчётов): " + errText(E3));
		End Try;
	End Sub bindFilterCombos;
'''
t = t[:m.start()] + new_bind + t[m.end():]
log.append('bindFilterCombos: combo1 + combo9 + combo11')

# константа PFORM
if not re.search(r'^\s*Const C_NSI_PFORM\s*=', t, re.M):
    mm = re.search(r'^(\s*)Const C_NSI_RDSD_ACTVTS\s*= "[^"]*";[^\n]*$', t, re.M)
    t = t[:mm.end()] + '\n' + mm.group(1) + 'Const C_NSI_PFORM = "PFORM";   // формы отчётов' + t[mm.end():]
    log.append('добавлена C_NSI_PFORM')

# ============ 2. filtersDefs ============
if 'ACTVTS|ACTVTS|DICT' not in t:
    t = t.replace('"D.ZTYPEIND|ZTYPEIND|IN;', '"ACTVTS|ACTVTS|DICT;D.ZTYPEIND|ZTYPEIND|IN;', 1)
    t = t.replace('"D.ZINDTXT1|ZINDTXT1|LIKE;"', '"D.ZINDTXT1|ZINDTXT1|LIKE;ZF_NUMB|ZF_NUMB|FORM;"', 1)
    log.append('filtersDefs: + ACTVTS (DICT), + ZF_NUMB (FORM)')

# ============ 3. buildFilterSql: DICT/FORM ============
if 'Function dictFilterSql' not in t:
    helpers = '''
	/// <summary>Условие по виду деятельности: код показателя из RDSD_INDS с отметкой ACTVTS</summary>
	Function dictFilterSql(paramId: String): String;
	Begin
		Return "        AND (D.ZLIB_INDC IN (SELECT i.CODE FROM " + nsiTable(C_NSI_RDSD_INDS)
			+ " i WHERE i.ACTVTS IN (:" + paramId + "))" + C_CRLF
			+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
	End Function dictFilterSql;

	/// <summary>Условие по формам отчётов: существует форма ZF_NUMB для показателя/года/СП</summary>
	Function formFilterSql(paramId: String): String;
	Begin
		Return "        AND (EXISTS (SELECT 1 FROM TBL_ZIDNFORM f WHERE f.ZLIB_INDC = D.zlib_indc"
			+ " AND f.GJAHR = D.calyear AND f.PLANT = D.plant AND f.ZF_NUMB IN (:" + paramId + "))" + C_CRLF
			+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
	End Function formFilterSql;
'''
    mi = re.search(r'\n\t/// <summary>Декларативная сборка блока фильтров', t)
    t = t[:mi.start()] + '\n' + helpers + t[mi.start():]

# заменить тело buildFilterSql на версию с DICT/FORM
mb = re.search(r'\n\t/// <summary>Декларативная сборка блока фильтров[^\n]*\n\tFunction buildFilterSql: String;[\s\S]*?\n\tEnd Function buildFilterSql;', t)
if mb:
    new_bf = '''
	/// <summary>Декларативная сборка блока фильтров по filtersDefs (виды: IN / DATE / LIKE / DICT / FORM)</summary>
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
			If kind = "DICT" Then
				res := res + dictFilterSql(paramId);
			Else
				If kind = "FORM" Then
					res := res + formFilterSql(paramId);
				Else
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
				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;
'''
    t = t[:mb.start()] + new_bf + t[mb.end():]
    log.append('buildFilterSql: + DICT / FORM')

# ============ 4. _comboMap ============
if '_comboMap.Add("ACTVTS"' not in t:
    t = t.replace('\t\t_comboMap.Add("PLANT", D_PLANT);',
                  '\t\t_comboMap.Add("ACTVTS", DimensionCombo9);\n\t\t_comboMap.Add("ZF_NUMB", DimensionCombo11);\n\t\t_comboMap.Add("PLANT", D_PLANT);', 1)
    log.append('_comboMap: + ACTVTS -> DimensionCombo9, + ZF_NUMB -> DimensionCombo11')

# ============ 5. paramAttrDefs ============
if 'ACTVTS=SNAME' not in t:
    t = t.replace('"ACTTYPE=ACTTYPE;', '"ACTTYPE=ACTTYPE;ACTVTS=SNAME;ZF_NUMB=ZF_NUMB;', 1)
    log.append('paramAttrDefs: + ACTVTS=SNAME, + ZF_NUMB=ZF_NUMB')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
