import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

log = []

# ============ «Владелец ТЭП» — справочная колонка (ТТ п.5: RDSD_INDS.OWNER -> RDSD_OWNERS.SHORT_NAME) ============
if 'CB_TEP_OWNER.Checked' not in t:
    anchor = '''		If (Not IsNull(CB_TEP_FORM_OF_SNG)) And CB_TEP_FORM_OF_SNG.Checked Then'''
    block = '''		If (Not IsNull(CB_TEP_OWNER)) And CB_TEP_OWNER.Checked Then
			// владелец ТЭП: RDSD_INDS.OWNER -> RDSD_OWNERS.SHORT_NAME (ТТ, п.5)
			refsTech := refsTech + "|owner_name";
			refCols := refCols
				+ "        (SELECT o.""SHORT_NAME"" FROM " + nsiTable(C_NSI_RDSD_INDS) + " i3" + C_CRLF
				+ "            JOIN " + nsiTable(C_NSI_RDSD_OWNERS) + " o ON o.""KEY"" = i3.OWNER" + C_CRLF
				+ "            WHERE i3.CODE = v.zlib_indc) AS ""Владелец ТЭП""," + C_CRLF;
		End If;
''' + anchor
    if anchor in t:
        t = t.replace(anchor, block, 1)
        log.append('refCols: + «Владелец ТЭП» (RDSD_OWNERS.SHORT_NAME)')
    # обновить комментарий блока
    t = t.replace('// Справочные колонки — по чек-боксам «Вид деятельности», «Вид показателя», «Формы ТЭП СНГ»',
                  '// Справочные колонки — по чек-боксам «Вид деятельности», «Вид показателя», «Формы ТЭП СНГ», «Владелец ТЭП»')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
