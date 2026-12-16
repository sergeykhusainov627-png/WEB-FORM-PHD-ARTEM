import io, hashlib

dst = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (2) fixed.txt'
t = io.open(dst, encoding='utf-8').read().replace('\r\n', '\n')

# 1) диагностика в getSelectedTypeIds (ветка комбо)
old1 = '''			If list.Count > 0 Then
				Return list;
			End If;
		End If;
		// запасной путь — параметр ссылки ZTYPEIND'''
new1 = '''			If list.Count > 0 Then
				Debug.WriteLine("[АнализТЭП/форма] getSelectedTypeIds (комбо D_ZTYPEIND): " + list.Count.ToString + " -> " + list.Text(","));
				Return list;
			End If;
		End If;
		// запасной путь — параметр ссылки ZTYPEIND'''
if old1 not in t:
    raise SystemExit('Не найден блок возврата в getSelectedTypeIds')
t = t.replace(old1, new1, 1)

# 2) диагностика в addExtraForTypes
old2 = '''		ids := getSelectedTypeIds;
		If ids.Count = 0 Then
			Return;
		End If;'''
new2 = '''		ids := getSelectedTypeIds;
		Debug.WriteLine("[АнализТЭП/форма] addExtraForTypes: типов данных " + ids.Count.ToString + " -> " + ids.Text(","));
		If ids.Count = 0 Then
			Return;
		End If;'''
if old2 not in t:
    raise SystemExit('Не найден блок ids := getSelectedTypeIds в addExtraForTypes')
t = t.replace(old2, new2, 1)

io.open(dst, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(dst, 'rb').read()
print('готово; строк:', t.count('\n') + 1, '; байт:', len(b))
print('SHA-256:', hashlib.sha256(b).hexdigest())
