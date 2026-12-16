import io, hashlib

dst = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (2) fixed.txt'
t = io.open(dst, encoding='utf-8').read().replace('\r\n', '\n')

old = '''	/// <summary>Значения параметра ZTYPEIND (выбранные типы данных) списком строк</summary>
	Function getSelectedTypeIds: StringList;
	Var
		params: IHashtable;
		value: Variant;
		arr: Array;
		list: StringList;
		i: Integer;
	Begin
		list := New StringList.Create;
		If IsNull(Hyperlink.ParameterManager) Then
			Return list;
		End If;
		params := Hyperlink.ParameterManager.Params;
		If IsNull(params) Then
			Return list;
		End If;
		If Not params.Contains(C_PARAM_ZTYPEIND) Then
			Return list;
		End If;
		value := params.Item(C_PARAM_ZTYPEIND);
		If IsNull(value) Then
			Return list;
		End If;
		If value Is Array Then
			arr := value As Array;
			For i := 0 To arr.Length - 1 Do
				Try
					If Not IsNull(arr[i]) Then
						If Not (arr[i] As String).IsEmpty Then
							list.Add(arr[i] As String);
						End If;
					End If;
				Except On E: Exception Do
					Debug.WriteLine("[АнализТЭП/форма] элемент ZTYPEIND не строка: " + E.Message);
				End Try;
			End For;
		Else
			Try
				list.Add(value As String);
			Except On E: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] значение ZTYPEIND не строка: " + E.Message);
			End Try;
		End If;
		Return list;
	End Function getSelectedTypeIds;'''

new = '''	/// <summary>Значения ZTYPEIND (выбранные типы данных) списком строк</summary>
	Function getSelectedTypeIds: StringList;
	Var
		params: IHashtable;
		value: Variant;
		arr: Array;
		list: StringList;
		i: Integer;
	Begin
		list := New StringList.Create;
		// сначала отметка комбо D_ZTYPEIND: обработчиков OnSelectionChange у комбо нет,
		// поэтому параметр ссылки ZTYPEIND может остаться от начальной установки и не содержать
		// все отмеченные типы (например «План» и «Факт» одновременно)
		value := paramValues(C_PARAM_ZTYPEIND);
		If Not IsNull(value) Then
			If value Is Array Then
				arr := value As Array;
				For i := 0 To arr.Length - 1 Do
					Try
						If Not IsNull(arr[i]) Then
							If Not (arr[i] As String).IsEmpty Then
								list.Add(arr[i] As String);
							End If;
						End If;
					Except On E: Exception Do
						Debug.WriteLine("[АнализТЭП/форма] элемент ZTYPEIND не строка: " + E.Message);
					End Try;
				End For;
			Else
				Try
					If Not (value As String).IsEmpty Then
						list.Add(value As String);
					End If;
				Except On E: Exception Do
					Debug.WriteLine("[АнализТЭП/форма] значение ZTYPEIND не строка: " + E.Message);
				End Try;
			End If;
			If list.Count > 0 Then
				Return list;
			End If;
		End If;
		// запасной путь — параметр ссылки ZTYPEIND
		If IsNull(Hyperlink.ParameterManager) Then
			Return list;
		End If;
		params := Hyperlink.ParameterManager.Params;
		If IsNull(params) Then
			Return list;
		End If;
		If Not params.Contains(C_PARAM_ZTYPEIND) Then
			Return list;
		End If;
		value := params.Item(C_PARAM_ZTYPEIND);
		If IsNull(value) Then
			Return list;
		End If;
		If value Is Array Then
			arr := value As Array;
			For i := 0 To arr.Length - 1 Do
				Try
					If Not IsNull(arr[i]) Then
						If Not (arr[i] As String).IsEmpty Then
							list.Add(arr[i] As String);
						End If;
					End If;
				Except On E: Exception Do
					Debug.WriteLine("[АнализТЭП/форма] элемент ZTYPEIND не строка: " + E.Message);
				End Try;
			End For;
		Else
			Try
				list.Add(value As String);
			Except On E: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] значение ZTYPEIND не строка: " + E.Message);
			End Try;
		End If;
		Return list;
	End Function getSelectedTypeIds;'''

if old not in t:
    raise SystemExit('getSelectedTypeIds не найден (или уже изменён)')
t = t.replace(old, new, 1)

io.open(dst, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(dst, 'rb').read()
print('готово; строк:', t.count('\n') + 1, '; байт:', len(b))
print('SHA-256:', hashlib.sha256(b).hexdigest())
