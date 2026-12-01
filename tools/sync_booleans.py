import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

# setParamFromCombo -> Function Boolean (что-то установлено)
t = t.replace('	Sub setParamFromCombo(paramId: String; combo: IWebDimensionCombo; attrId: String);',
              '	Function setParamFromCombo(paramId: String; combo: IWebDimensionCombo; attrId: String): Boolean;', 1)
t = t.replace('''		If IsNull(combo) Then
			Return;
		End If;
		sel := combo.Selection;
		If IsNull(sel) Then
			Return;
		End If;
		If sel.SelectedCount = 0 Then
			Hyperlink.SetParamValue(paramId, "");
			Return;
		End If;
		dim := combo.DimInstance;
		If IsNull(dim) Then
			Return;
		End If;
		attrs := dim.Attributes;
		attr := attrs.FindById(attrId);
		If IsNull(attr) Then
			Debug.WriteLine("[АнализТЭП/форма] " + paramId + ": атрибут " + attrId + " не найден");
			Return;
		End If;
		vals := New Variant[sel.SelectedCount];
		For i := 0 To sel.SelectedCount - 1 Do
			idx := sel.Element(i);
			vals[i] := attr.Value(idx);
		End For;
		Hyperlink.SetParamValue(paramId, vals);
	End Sub setParamFromCombo;''',
'''		If IsNull(combo) Then
			Return False;
		End If;
		sel := combo.Selection;
		If IsNull(sel) Then
			Return False;
		End If;
		If sel.SelectedCount = 0 Then
			Hyperlink.SetParamValue(paramId, "");
			Return True;
		End If;
		dim := combo.DimInstance;
		If IsNull(dim) Then
			Return False;
		End If;
		attrs := dim.Attributes;
		attr := attrs.FindById(attrId);
		If IsNull(attr) Then
			Debug.WriteLine("[АнализТЭП/форма] " + paramId + ": атрибут " + attrId + " не найден");
			Return False;
		End If;
		vals := New Variant[sel.SelectedCount];
		For i := 0 To sel.SelectedCount - 1 Do
			idx := sel.Element(i);
			vals[i] := attr.Value(idx);
		End For;
		Hyperlink.SetParamValue(paramId, vals);
		Return True;
	End Function setParamFromCombo;''', 1)

# MATERIAL: если атрибута MATERIAL нет — пробуем CODE
t = t.replace('\t\t\tsetParamFromCombo("MATERIAL", D_MATERIAL, "MATERIAL");',
'''			If Not setParamFromCombo("MATERIAL", D_MATERIAL, "MATERIAL") Then
				setParamFromCombo("MATERIAL", D_MATERIAL, "CODE");
			End If;''', 1)

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
lines = t.split('\n')
i = next(k for k, l in enumerate(lines) if 'Function setParamFromCombo' in l)
print()
print('=== setParamFromCombo ===')
for k in range(i, i + 45):
    print('%4d | %s' % (k + 1, lines[k].rstrip()[:125]))
