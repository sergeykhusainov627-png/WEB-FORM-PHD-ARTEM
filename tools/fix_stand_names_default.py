import io, hashlib

dst = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (2) fixed.txt'
t = io.open(dst, encoding='utf-8').read().replace('\r\n', '\n')

# 1) Комментарий к addDimPair
old0 = '''\t/// <summary>
\t/// \tАналитика по чек-боксу: поле боковика и (при выводе кодов) пара «ключ, наименование».
\t/// \tТехнические поля (ZSIU_INDV_*, служебные) в вывод не попадают.
\t/// </summary>
\tSub addDimPair('''
new0 = '''\t/// <summary>
\t/// \tАналитика по чек-боксу: по умолчанию выводится наименование (&lt;поле&gt;_name из справочника НСИ),
\t/// \tа при отмеченном «Выводить коды аналитик» (CB_DISPLAY_CODE_ANALYT) — дополнительно ключ (код) слева.
\t/// \tЕсли наименования нет — выводится само поле. Технические поля (ZSIU_INDV_*, служебные) в вывод не попадают.
\t/// </summary>
\tSub addDimPair('''
if old0 not in t:
    raise SystemExit('Не найден комментарий addDimPair')
t = t.replace(old0, new0, 1)

# 2) Логика вывода: по умолчанию наименование, код — дополнительно при галочке
old1 = '''\t\taddDim(cols, groups, tech, fld, caption);
\t\tIf (Not IsNull(CB_DISPLAY_CODE_ANALYT)) And CB_DISPLAY_CODE_ANALYT.Checked Then
\t\t\tIf String.Contains(C_NAME_FIELDS, "," + fld + "_name,") Then
\t\t\t\taddDim(cols, groups, tech, fld + "_name", caption + " (наименование)");
\t\t\tEnd If;
\t\tEnd If;
\tEnd Sub addDimPair;'''
new1 = '''\t\t// По умолчанию — наименование (если для поля есть справочник НСИ);
\t\t// код (ключ) — дополнительно, при отмеченном «Выводить коды аналитик», слева от наименования.
\t\tIf String.Contains(C_NAME_FIELDS, "," + fld + "_name,") Then
\t\t\tIf (Not IsNull(CB_DISPLAY_CODE_ANALYT)) And CB_DISPLAY_CODE_ANALYT.Checked Then
\t\t\t\taddDim(cols, groups, tech, fld, caption + " (код)");
\t\t\tEnd If;
\t\t\taddDim(cols, groups, tech, fld + "_name", caption);
\t\tElse
\t\t\taddDim(cols, groups, tech, fld, caption);
\t\tEnd If;
\tEnd Sub addDimPair;'''
if old1 not in t:
    raise SystemExit('Не найден блок вывода в addDimPair')
t = t.replace(old1, new1, 1)

io.open(dst, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(dst, 'rb').read()
print('готово; строк:', t.count('\n') + 1, '; байт:', len(b))
print('SHA-256:', hashlib.sha256(b).hexdigest())
