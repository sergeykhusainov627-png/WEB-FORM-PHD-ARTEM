import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

old = '''		// Технические имена всех столбцов результата (для первой строки листа в отчёте)
		_sqlTech := _analyticTech;
		If Not String.Trim(refsTech).IsEmpty Then
			_sqlTech := _sqlTech + String.Replace(refsTech, "|", "|");
		End If;
		If Not _sqlExtraTech.IsEmpty Then
			_sqlTech := _sqlTech + "|" + _sqlExtraTech;
		End If;'''
new = '''		// Технические имена всех столбцов результата (для первой строки листа в отчёте)
		// порядок: аналитики | справочные | динамические
		_sqlTech := _analyticTech;
		If Not refsTech.IsEmpty Then
			_sqlTech := _sqlTech + refsTech;
		End If;
		If Not _sqlExtraTech.IsEmpty Then
			If Not _sqlTech.IsEmpty Then
				_sqlTech := _sqlTech + "|";
			End If;
			_sqlTech := _sqlTech + _sqlExtraTech;
		End If;'''
if old in t:
    t = t.replace(old, new, 1)
    print('сборка _sqlTech очищена (без лишнего String.Replace)')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

# показать фрагмент
lines = t.split('\n')
for i, l in enumerate(lines, 1):
    if '_sqlTech' in l or 'refsTech' in l:
        print('%5d | %s' % (i, l.strip()[:120]))
