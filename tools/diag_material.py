import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ================= 1. Диагностика фильтров в buildSql =================
old = '''				For i := 0 To arrNames.Length - 1 Do
					tempId := String.Trim(arrNames[i] As String);
					sql := String.Replace(sql, ":" + tempId, paramLiterals(params, tempId));
				End For;'''
new = '''				For i := 0 To arrNames.Length - 1 Do
					tempId := String.Trim(arrNames[i] As String);
					// диагностика: какие фильтры реально пришли из параметров
					tempText := paramText(params, tempId);
					If Not tempText.IsEmpty Then
						logRecord(C_LOG_OP_FORM, True, "", "", "фильтр " + tempId + " = " + tempText);
					End If;
					sql := String.Replace(sql, ":" + tempId, paramLiterals(params, tempId));
				End For;'''
if old in t:
    t = t.replace(old, new, 1)
    log.append('buildSql: журнал по каждому непустому фильтру')

# ================= 2. Страховка в D_MATERIALOnSelectionChange =================
old_h = '''	Sub D_MATERIALOnSelectionChange;
	Begin
		UpdateOpenDefHlinkFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
		Hyperlink.SetParamValueFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
	End Sub D_MATERIALOnSelectionChange;'''
new_h = '''	Sub D_MATERIALOnSelectionChange;
	Begin
		UpdateOpenDefHlinkFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
		Hyperlink.SetParamValueFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
		// страховка: если по атрибуту MATERIAL значение не встало — подставляем ключи выбора
		Try
			If IsNull(D_MATERIAL.Selection) Then
				Return;
			End If;
			If D_MATERIAL.Selection.SelectedCount = 0 Then
				Return;
			End If;
			If String.Trim(Hyperlink.ParameterManager.Params.Item("MATERIAL") As String).IsEmpty Then
				Hyperlink.SetParamValue("MATERIAL", D_MATERIAL.Selection.ToVariant);
				Debug.WriteLine("[АнализТЭП/форма] MATERIAL: атрибут не сработал, взяты ключи выбора");
			End If;
		Except On E: Exception Do
			Try
				Hyperlink.SetParamValue("MATERIAL", D_MATERIAL.Selection.ToVariant);
			Except On E2: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] MATERIAL: " + E2.Message);
			End Try;
		End Try;
	End Sub D_MATERIALOnSelectionChange;'''
if old_h in t:
    t = t.replace(old_h, new_h, 1)
    log.append('D_MATERIALOnSelectionChange: страховка через ToVariant')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
