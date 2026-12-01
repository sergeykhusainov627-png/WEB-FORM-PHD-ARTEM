import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ A. привязка справочников к DimensionCombo1/9/10/11 ============
if 'Sub bindFilterCombos' not in t:
    bind = '''
	/// <summary>
	/// 	Привязка справочников к комбо-фильтрам (по документам ТТ «Анализ и выгрузка данных ТЭП»):
	/// 	DimensionCombo1  — ЭСО покуп.        → SHORTCUT_TO_RDSD_SOLDTO_2
	/// 	DimensionCombo9  — Вид деятельности   → RDSD_ACTVTS (значение — SNAME)
	/// 	DimensionCombo10 — Вид показателя     → RDSD_INDS
	/// 	DimensionCombo11 — Формы отчётов      → PFORM (номер формы ZF_NUMB)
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
				DimensionCombo1.DimInstance := mb.ItemByIdNamespace(C_NSI_SHORTCUT_TO_RDSD_SOLDTO_2, baKey).Open(Null) As IDimInstance;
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
			If Not IsNull(DimensionCombo10) And IsNull(DimensionCombo10.DimInstance) Then
				DimensionCombo10.DimInstance := mb.ItemByIdNamespace(C_NSI_RDSD_INDS, baKey).Open(Null) As IDimInstance;
			End If;
		Except On E3: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] DimensionCombo10 (Вид показателя): " + errText(E3));
		End Try;
		Try
			If Not IsNull(DimensionCombo11) And IsNull(DimensionCombo11.DimInstance) Then
				DimensionCombo11.DimInstance := mb.ItemByIdNamespace(C_NSI_PFORM, baKey).Open(Null) As IDimInstance;
			End If;
		Except On E4: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] DimensionCombo11 (Формы отчётов): " + errText(E4));
		End Try;
	End Sub bindFilterCombos;
'''
    m = re.search(r'\n\tSub initialization;', t)
    t = t[:m.start()] + '\n' + bind + t[m.start():]
    # вызов в initialization
    t = t.replace('\tSub initialization;\n\tBegin\n', '\tSub initialization;\n\tBegin\n\t\tbindFilterCombos;\n', 1)
    log.append('добавлена bindFilterCombos + вызов в initialization')

# константы справочников (если отсутствуют)
for const, val in (('C_NSI_RDSD_ACTVTS', 'RDSD_ACTVTS'), ('C_NSI_PFORM', 'PFORM')):
    if const not in t:
        m = re.search(r'^(\s*)Const C_NSI_RDSD_INDS\s*= "[^"]*";[^\n]*$', t, re.M)
        t = t[:m.end()] + '\n' + m.group(1) + 'Const %s = "%s";' % (const, val) + t[m.end():]
        log.append('добавлена константа ' + const)

# ============ B. filtersDefs: новые фильтры ACTVTS (DICT) и ZF_NUMB (FORM) ============
if 'ACTVTS|ACTVTS|DICT' not in t:
    t = t.replace('"D.ZTYPEIND|ZTYPEIND|IN;', '"ACTVTS|ACTVTS|DICT;D.ZTYPEIND|ZTYPEIND|IN;', 1)
    t = t.replace('"D.ZINDTXT1|ZINDTXT1|LIKE;"', '"D.ZINDTXT1|ZINDTXT1|LIKE;ZF_NUMB|ZF_NUMB|FORM;"', 1)
    log.append('filtersDefs: добавлены ACTVTS (DICT) и ZF_NUMB (FORM)')

# ============ C. buildFilterSql: поддержка DICT и FORM ============
if 'kind = "DICT"' not in t:
    old = '''			If kind = "DATE" Then'''
    new = '''			If kind = "DICT" Then
				// вид деятельности: код показателя из RDSD_INDS, у которого ACTVTS в отметке
				res := res + "        AND (D.ZLIB_INDC IN (SELECT i.CODE FROM " + nsiTable(C_NSI_RDSD_INDS) + " i WHERE i.ACTVTS IN (:" + paramId + "))" + C_CRLF
					+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
			Else
				If kind = "FORM" Then
					// формы отчётов: по коду показателя/году/СП есть форма ZF_NUMB из отметки
					res := res + "        AND (EXISTS (SELECT 1 FROM TBL_ZIDNFORM f WHERE f.ZLIB_INDC = D.zlib_indc AND f.GJAHR = D.calyear AND f.PLANT = D.plant AND f.ZF_NUMB IN (:" + paramId + "))" + C_CRLF
						+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
				Else
					If kind = "DATE" Then'''
    if old in t:
        t = t.replace(old, new, 1)
        # закрыть два дополнительных End If
        t = t.replace('''				End If;
		End For;
		Return res;
	End Function buildFilterSql;''',
'''					End If;
				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;''', 1)
        log.append('buildFilterSql: ветки DICT и FORM')

# ============ D. _comboMap: новые комбо ============
if '_comboMap.Add("ZPH_ESO2", DimensionCombo1)' not in t:
    t = t.replace('_comboMap.Add("ZPH_ESO2", D_ZPH_ESO2);', '_comboMap.Add("ZPH_ESO2", DimensionCombo1);', 1)
    t = t.replace('_comboMap.Add("PLANT", D_PLANT);',
                  '_comboMap.Add("ACTVTS", DimensionCombo9);\n\t\t_comboMap.Add("ZF_NUMB", DimensionCombo11);\n\t\t_comboMap.Add("PLANT", D_PLANT);', 1)
    log.append('_comboMap: ZPH_ESO2 -> DimensionCombo1, ACTVTS -> DimensionCombo9, ZF_NUMB -> DimensionCombo11')

# ============ E. paramAttrDefs: атрибуты новых фильтров ============
if 'ACTVTS=SNAME' not in t:
    t = t.replace('"ACTTYPE=ACTTYPE;', '"ACTTYPE=ACTTYPE;ACTVTS=SNAME;ZF_NUMB=ZF_NUMB;', 1)
    log.append('paramAttrDefs: ACTVTS=SNAME, ZF_NUMB=ZF_NUMB')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
