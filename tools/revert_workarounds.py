import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. applyAll: убрать syncFilterParams ============
t = t.replace('''			// параметры фильтров берём прямо из отметок комбо (не зависим от OnSelectionChange)
			syncFilterParams;
			RefreshFieldList;''', '''			RefreshFieldList;''', 1)
log.append('applyAll: убран syncFilterParams')

# ============ 2. удалить setParamFromCombo и syncFilterParams ============
for name in ('setParamFromCombo', 'syncFilterParams'):
    m = re.search(r'\n\t/// <summary>[\s\S]*?\n\t(?:Sub|Function) ' + name + r'[\s\S]*?\n\tEnd (?:Sub|Function) ' + name + r';', t)
    if m:
        t = t[:m.start()] + t[m.end():]
        log.append('удалена ' + name)
    else:
        m2 = re.search(r'\n\t(?:Sub|Function) ' + name + r'[\s\S]*?\n\tEnd (?:Sub|Function) ' + name + r';', t)
        if m2:
            t = t[:m2.start()] + t[m2.end():]
            log.append('удалена ' + name)

# ============ 3. D_MATERIALOnSelectionChange: вернуть простой вариант ============
m = re.search(r'\n\tSub D_MATERIALOnSelectionChange;[\s\S]*?\n\tEnd Sub D_MATERIALOnSelectionChange;', t)
if m:
    t = t[:m.start()] + '''
	Sub D_MATERIALOnSelectionChange;
	Begin
		UpdateOpenDefHlinkFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
		Hyperlink.SetParamValueFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
	End Sub D_MATERIALOnSelectionChange;''' + t[m.end():]
    log.append('D_MATERIALOnSelectionChange: возвращён простой вариант')

# ============ 4. showFound: убрать отладочный префикс ============
t = t.replace('''		If Not IsNull(TextArea1) Then
			// отладка: отметки фильтров — в начале текста (потом уберём)
			TextArea1.Text := selectionsDebugText + text + C_CRLF + Hyperlink.Action;
		End If;''',
'''		If Not IsNull(TextArea1) Then
			TextArea1.Text := text + C_CRLF + Hyperlink.Action;
		End If;''', 1)
log.append('showFound: убран отладочный префикс отметок')

# ============ 5. удалить selectionDebugText / selectionsDebugText ============
for name in ('selectionDebugText', 'selectionsDebugText'):
    m = re.search(r'\n\t/// <summary>[^\n]*\n\tFunction ' + name + r'[\s\S]*?\n\tEnd Function ' + name + r';', t)
    if m:
        t = t[:m.start()] + t[m.end():]
        log.append('удалена ' + name)
    else:
        m2 = re.search(r'\n\tFunction ' + name + r'[\s\S]*?\n\tEnd Function ' + name + r';', t)
        if m2:
            t = t[:m2.start()] + t[m2.end():]
            log.append('удалена ' + name)

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
print('контроль: syncFilterParams =', t.count('syncFilterParams'),
      '; setParamFromCombo =', t.count('setParamFromCombo'),
      '; selectionsDebugText =', t.count('selectionsDebugText'))
