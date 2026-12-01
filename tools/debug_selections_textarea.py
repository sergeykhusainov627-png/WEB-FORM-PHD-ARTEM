import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

combos = [
    ('PLANT', 'D_PLANT'), ('CALYEAR', 'D_CALYEAR'), ('ZLIB_INDC', 'D_ZLIB_INDC'),
    ('ZPHD_STAT', 'D_ZPHD_STAT'), ('ZTYPEIND', 'D_ZTYPEIND'), ('VENDOR', 'D_VENDOR'),
    ('SOLD_TO', 'D_SOLD_TO'), ('ZHRGRPMO', 'D_ZHRGRPMO'), ('PROFIT_CTR', 'D_PROFIT_CTR'),
    ('COSTCENTER', 'D_COSTCENTER'), ('ZORGUNIT', 'D_ZORGUNIT'), ('ZPH_USR2', 'D_ZPH_USR2'),
    ('ACTTYPE', 'D_ACTTYPE'), ('ZEQUI', 'D_ZEQUI'), ('ZCLSVOBOR', 'D_ZCLSVOBOR'),
    ('MATERIAL', 'D_MATERIAL'), ('ZFUNC_LOC', 'D_ZFUNC_LOC'), ('ZSIU_FLD', 'D_ZSIU_FLD'),
    ('POSID', 'D_POSID'), ('ZLIB_INFS', 'D_ZLIB_INFS'), ('PERIOD_TYPE', 'D_PERIOD_TYPE'),
]

# ============ 1. Функции отладочной отметки ============
if 'Function selectionsDebugText' not in t:
    calls = '\n'.join('\t\tres := res + selectionDebugText("%s", %s);' % (pid, cb) for pid, cb in combos)
    func = '''
	/// <summary>Отладочный текст отметки одного измерения (для TextArea1)</summary>
	Function selectionDebugText(paramId: String; combo: IWebDimensionCombo): String;
	Begin
		If IsNull(combo) Then
			Return "";
		End If;
		Try
			If IsNull(combo.Selection) Then
				Return "";
			End If;
			If combo.Selection.SelectedCount = 0 Then
				Return "";
			End If;
			Return paramId + " [" + combo.Selection.SelectedCount.ToString + "]: " + combo.Selection.ToString + C_CRLF;
		Except On E: Exception Do
			Return paramId + ": ошибка чтения отметки (" + E.Message + ")" + C_CRLF;
		End Try;
	End Function selectionDebugText;

	/// <summary>Отладочный текст отметок всех фильтров (для TextArea1)</summary>
	Function selectionsDebugText: String;
	Var
		res: String;
		i: Integer;
		dimSel: IDimSelection;
		arr: Array;
	Begin
		res := "";
		Try
''' + calls + '''
		Except On E: Exception Do
			Return res + "ошибка чтения отметок: " + E.Message + C_CRLF;
		End Try;
		Return res;
	End Function selectionsDebugText;
'''
    m = re.search(r'\n\tSub showFound', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлены selectionDebugText / selectionsDebugText (%d измерений)' % len(combos))

# ============ 2. Префикс в showFound ============
old = '''		If Not IsNull(TextArea1) Then
			TextArea1.Text := text + C_CRLF + Hyperlink.Action;
		End If;'''
new = '''		If Not IsNull(TextArea1) Then
			// отладка: отметки фильтров — в начале текста (потом уберём)
			TextArea1.Text := selectionsDebugText + text + C_CRLF + Hyperlink.Action;
		End If;'''
if old in t:
    t = t.replace(old, new, 1)
    log.append('showFound: отметки фильтров в начале TextArea1')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
