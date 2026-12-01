import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. константа справочника RDSD_GROUPS ============
if not re.search(r'^\s*Const C_NSI_RDSD_GROUPS\s*=', t, re.M):
    mm = re.search(r'^(\s*)Const C_NSI_RDSD_ACTVTS\s*= "[^"]*";[^\n]*$', t, re.M)
    t = t[:mm.end()] + '\n' + mm.group(1) + 'Const C_NSI_RDSD_GROUPS = "RDSD_GROUPS";   // группы (виды) показателей' + t[mm.end():]
    log.append('добавлена C_NSI_RDSD_GROUPS')

# ============ 2. привязка DimensionCombo10 ============
if 'DimensionCombo10.DimInstance' not in t:
    anchor = '''		Try
			If Not IsNull(DimensionCombo11) And IsNull(DimensionCombo11.DimInstance) Then'''
    block = '''		Try
			If Not IsNull(DimensionCombo10) And IsNull(DimensionCombo10.DimInstance) Then
				DimensionCombo10.DimInstance := mb.ItemByIdNamespace(C_NSI_RDSD_GROUPS, baKey).Open(Null) As IDimInstance;
			End If;
		Except On E2b: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] DimensionCombo10 (Вид показателя): " + errText(E2b));
		End Try;
''' + anchor
    if anchor in t:
        t = t.replace(anchor, block, 1)
        log.append('bindFilterCombos: + DimensionCombo10 -> RDSD_GROUPS')
    # комментарий шапки
    t = t.replace('/// \tDimensionCombo9  — Вид деятельности → RDSD_ACTVTS (значение SNAME) через RDSD_INDS.ACTVTS',
                  '/// \tDimensionCombo9  — Вид деятельности → RDSD_ACTVTS (SNAME), через RDSD_INDS.ACTVTS\n\t/// \tDimensionCombo10 — Вид показателя   → RDSD_GROUPS (KEY), через RDSD_INDS.GROUPS')

# ============ 3. filtersDefs: ZLIB_INDC|GROUPS|GROUP ============
if '|GROUPS|GROUP' not in t:
    t = t.replace('ACTVTS|ACTVTS|DICT;', 'ACTVTS|ACTVTS|DICT;ZLIB_INDC|GROUPS|GROUP;', 1)
    log.append('filtersDefs: + ZLIB_INDC|GROUPS|GROUP')

# ============ 4. groupFilterSql + ветка в buildFilterSql ============
if 'Function groupFilterSql' not in t:
    func = '''
	/// <summary>Условие по виду показателя: показатели, у которых RDSD_INDS.GROUPS в отметке RDSD_GROUPS</summary>
	Function groupFilterSql(paramId: String): String;
	Begin
		Return "        AND (D.ZLIB_INDC IN (SELECT i.CODE FROM " + nsiTable(C_NSI_RDSD_INDS) + " i"
			+ " JOIN " + nsiTable(C_NSI_RDSD_GROUPS) + " g ON i.GROUPS = g.""KEY"""
			+ " WHERE g.""KEY"" IN (:" + paramId + "))" + C_CRLF
			+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
	End Function groupFilterSql;
'''
    mi = re.search(r'\n\t/// <summary>Условие по виду деятельности', t)
    t = t[:mi.start()] + '\n' + func + t[mi.start():]
    log.append('добавлена groupFilterSql')

# ветка GROUP в buildFilterSql
if 'kind = "GROUP"' not in t:
    old = '''			If kind = "DICT" Then
				res := res + dictFilterSql(paramId);
			Else'''
    new = '''			If kind = "GROUP" Then
				res := res + groupFilterSql(paramId);
			Else
				If kind = "DICT" Then
					res := res + dictFilterSql(paramId);
				Else'''
    if old in t:
        t = t.replace(old, new, 1)
        # закрыть дополнительный End If: найти конец ветки
        t = t.replace('''				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;''',
'''					End If;
				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;''', 1)
        log.append('buildFilterSql: + вид GROUP')

# ============ 5. _comboMap + paramAttrDefs ============
if '_comboMap.Add("GROUPS"' not in t:
    t = t.replace('\t\t_comboMap.Add("ACTVTS", DimensionCombo9);',
                  '\t\t_comboMap.Add("ACTVTS", DimensionCombo9);\n\t\t_comboMap.Add("GROUPS", DimensionCombo10);', 1)
    t = t.replace('ACTVTS=SNAME;', 'ACTVTS=SNAME;GROUPS=;', 1)
    log.append('_comboMap/paramAttrDefs: + GROUPS -> DimensionCombo10 (значение — ключи справочника)')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
