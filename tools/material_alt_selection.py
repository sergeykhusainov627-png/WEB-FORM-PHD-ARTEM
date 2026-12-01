import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

# найти текущий обработчик
m = re.search(r'\n\tSub D_MATERIALOnSelectionChange;[\s\S]*?\n\tEnd Sub D_MATERIALOnSelectionChange;', t)
if not m:
    print('ВНИМАНИЕ: D_MATERIALOnSelectionChange не найден')
else:
    new = '''
	Sub D_MATERIALOnSelectionChange;
	Var
		dim: IDimInstance;
		sel: IDimSelection;
		attrs: IDimAttributesInstance;
		attr: IDimAttributeInstance;
		vals: Array Of Variant;
		i, idx: Integer;
		ok: Boolean;
	Begin
		// Альтернативный способ получения отметки справочника материалов:
		// значения атрибута MATERIAL берём напрямую из справочника по отметке комбо
		ok := False;
		Try
			sel := D_MATERIAL.Selection;
			If IsNull(sel) Or (sel.SelectedCount = 0) Then
				Hyperlink.SetParamValue("MATERIAL", "");
				Return;
			End If;
			dim := MetabaseClass.Active.ItemByIdNamespace(C_NSI_RDSD_MATERIAL,
				MetabaseClass.Active.GetObjectKeyById(C_NSI_NAMESPACE_ID)).Open(Null) As IDimInstance;
			attrs := dim.Attributes;
			attr := attrs.FindById("MATERIAL");
			If IsNull(attr) Then
				attr := attrs.FindById("CODE");
			End If;
			If IsNull(attr) Then
				Debug.WriteLine("[АнализТЭП/форма] MATERIAL: атрибут MATERIAL/CODE в справочнике не найден");
			Else
				vals := New Variant[sel.SelectedCount];
				For i := 0 To sel.SelectedCount - 1 Do
					idx := sel.Element(i);
					vals[i] := attr.Value(idx);
				End For;
				Hyperlink.SetParamValue("MATERIAL", vals);
				ok := True;
				logRecord(C_LOG_OP_FORM, True, "", "", "MATERIAL: значений из справочника — " + sel.SelectedCount.ToString);
			End If;
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] MATERIAL (альтернативный способ): " + E.Message);
		End Try;
		If Not ok Then
			// старый путь — через привязку атрибута в параметре
			UpdateOpenDefHlinkFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
			Hyperlink.SetParamValueFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");
		End If;
	End Sub D_MATERIALOnSelectionChange;'''
    t = t[:m.start()] + new + t[m.end():]
    print('D_MATERIALOnSelectionChange заменён на альтернативный способ')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
