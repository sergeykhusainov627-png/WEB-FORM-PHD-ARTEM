import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ================= 1. Шаблон: Forms_Agg -> плейсхолдер =================
old_tpl = '''		"WITH" + C_CRLF
		+ "Forms_Agg AS (" + C_CRLF
		+ "    SELECT ZLIB_INDC, GJAHR, PLANT," + C_CRLF
		+ "           STRING_AGG(DISTINCT ZF_NUMB, ', ') FILTER (WHERE ZF_NUMB IS NOT NULL AND ZF_NUMB <> '') AS forms_text" + C_CRLF
		+ "    FROM TBL_ZIDNFORM" + C_CRLF
		+ "    WHERE ZLIB_INDC IN (:ZLIB_INDC) AND GJAHR IN (:CALYEAR) AND PLANT IN (:PLANT)" + C_CRLF
		+ "    GROUP BY ZLIB_INDC, GJAHR, PLANT" + C_CRLF
		+ ")," + C_CRLF
		+ "src AS (" + C_CRLF'''
new_tpl = '''		"WITH" + C_CRLF
		+ "    :FORMS_AGG_CTE" + C_CRLF
		+ "src AS (" + C_CRLF'''
if old_tpl in t:
    t = t.replace(old_tpl, new_tpl, 1)
    log.append('шаблон: Forms_Agg -> :FORMS_AGG_CTE')

# ================= 2. buildSql: условная сборка CTE =================
if ':FORMS_AGG_CTE' in t and 'formsCte := ' not in t:
    anchor = '\t\tsql := String.Replace(sql, ":ANALYTIC_COLS", listTextSep(cols, ", "));'
    block = '''\t\t// CTE Forms_Agg нужен только для колонки «Формы ТЭП СНГ»
		formsCte := "";
		If (Not IsNull(CB_TEP_FORM_OF_SNG)) And CB_TEP_FORM_OF_SNG.Checked Then
			formsCte := "Forms_Agg AS (" + C_CRLF
				+ "    SELECT ZLIB_INDC, GJAHR, PLANT," + C_CRLF
				+ "           STRING_AGG(DISTINCT ZF_NUMB, ', ') FILTER (WHERE ZF_NUMB IS NOT NULL AND ZF_NUMB <> '') AS forms_text" + C_CRLF
				+ "    FROM TBL_ZIDNFORM" + C_CRLF
				+ "    WHERE ZLIB_INDC IN (:ZLIB_INDC) AND GJAHR IN (:CALYEAR) AND PLANT IN (:PLANT)" + C_CRLF
				+ "    GROUP BY ZLIB_INDC, GJAHR, PLANT" + C_CRLF
				+ ")," + C_CRLF;
		End If;
		sql := String.Replace(sql, ":FORMS_AGG_CTE", formsCte);
''' + anchor
    t = t.replace(anchor, block, 1)
    log.append('buildSql: Forms_Agg собирается только при включённом CB_TEP_FORM_OF_SNG')

# переменная
if 'formsCte' in t and 'formsCte: String;' not in t.split('Function buildSql')[1][:700]:
    t = t.replace('\t\tsrcD, srcNames, fld, expr, joins, alias: String;',
                  '\t\tsrcD, srcNames, fld, expr, joins, alias, formsCte: String;', 1)
    log.append('переменная formsCte')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
