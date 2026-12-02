import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. таблица связи RDSD_INDS ↔ RDSD_GROUPS (t1895280a20) ============
if 'Function groupsLinkTable' not in t:
    func = '''
	/// <summary>
	/// 	Таблица связи «показатель ↔ группа» (один ко многим): <таблица RDSD_INDS> + "a20",
	/// 	колонки: rfr = RDSD_INDS."KEY", vlu = RDSD_GROUPS."KEY".
	/// </summary>
	Function groupsLinkTable: String;
	Begin
		Return nsiTable(C_NSI_RDSD_INDS) + "a20";
	End Function groupsLinkTable;
'''
    m = re.search(r'\n\tFunction groupFilterSql', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена groupsLinkTable (t1895280a20)')

# ============ 2. groupFilterSql: связь через таблицу связи ============
m = re.search(r'\n\t/// <summary>Условие по виду показателя[\s\S]*?\n\tEnd Function groupFilterSql;', t)
if m:
    new = '''
	/// <summary>Условие по виду показателя: группы показателя из таблицы связи t1895280a20</summary>
	Function groupFilterSql(paramId: String): String;
	Begin
		Return "        AND (D.ZLIB_INDC IN (SELECT i.CODE FROM " + nsiTable(C_NSI_RDSD_INDS) + " i"
			+ " JOIN " + groupsLinkTable + " a20 ON a20.rfr = i.""KEY"""
			+ " JOIN " + nsiTable(C_NSI_RDSD_GROUPS) + " g ON g.""KEY"" = a20.vlu"
			+ " WHERE g.""KEY"" IN (:" + paramId + "))" + C_CRLF
			+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
	End Function groupFilterSql;
'''
    t = t[:m.start()] + new + t[m.end():]
    log.append('groupFilterSql: JOIN t1895280a20 (rfr/vlu) вместо i.GROUPS')

# ============ 3. refCols: агрегированные группы по чек-боксу CB_IND_TYPE ============
if 'CB_IND_TYPE.Checked' not in t:
    anchor = '''		If (Not IsNull(CB_TEP_FORM_OF_SNG)) And CB_TEP_FORM_OF_SNG.Checked Then'''
    block = '''		If (Not IsNull(CB_IND_TYPE)) And CB_IND_TYPE.Checked Then
			// вид показателя: все группы показателя, агрегированные через запятую
			refsTech := refsTech + "|groups_text";
			refCols := refCols
				+ "        (SELECT string_agg(g.""name"", ', ' ORDER BY g.""name"") FROM " + nsiTable(C_NSI_RDSD_INDS) + " i2" + C_CRLF
				+ "            JOIN " + groupsLinkTable + " a20 ON a20.rfr = i2.""KEY""" + C_CRLF
				+ "            JOIN " + nsiTable(C_NSI_RDSD_GROUPS) + " g ON g.""KEY"" = a20.vlu" + C_CRLF
				+ "            WHERE i2.CODE = v.zlib_indc) AS ""Вид показателя""," + C_CRLF;
		End If;
''' + anchor
    if anchor in t:
        t = t.replace(anchor, block, 1)
        log.append('refCols: + «Вид показателя» (string_agg по группам) при CB_IND_TYPE')
    # обновить комментарий блока
    t = t.replace('// Справочные колонки — по чек-боксам «Вид деятельности» и «Формы ТЭП СНГ»',
                  '// Справочные колонки — по чек-боксам «Вид деятельности», «Вид показателя», «Формы ТЭП СНГ»')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
