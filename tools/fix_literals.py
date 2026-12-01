import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

def find(name):
    i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Function ' + name + r'\b', l))
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function ' + name + r';', lines[k]))
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    return s, j

s1, e1 = find('literalsText')
s2, e2 = find('paramLiterals')

new = '''	/// <summary>SQL-литералы из значения (массив или скаляр); пусто -> ''</summary>
	Function literalsFromValue(value: Variant): String;
	Var
		arr: Array;
		i: Integer;
		res: String;
	Begin
		If IsNull(value) Then
			Return "''";
		End If;
		Try
			If value Is Array Then
				arr := value As Array;
				res := "";
				For i := 0 To arr.Length - 1 Do
					If i > 0 Then
						res := res + ",";
					End If;
					res := res + quoteLiteral(arr[i] As String);
				End For;
				Return res;
			End If;
			Return quoteLiteral(value As String);
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] literalsFromValue: " + E.Message);
			Return "''";
		End Try;
	End Function literalsFromValue;

	/// <summary>SQL-литералы из значения отметки/параметра</summary>
	Function literalsText(vals: Variant): String;
	Begin
		Return literalsFromValue(vals);
	End Function literalsText;

	/// <summary>SQL-литералы из значения параметра гиперссылки (если он есть)</summary>
	Function paramLiterals(params: IHashtable; paramId: String): String;
	Begin
		If IsNull(params) Or (Not params.Contains(paramId)) Then
			Return "''";
		End If;
		Return literalsFromValue(params.Item(paramId));
	End Function paramLiterals;
'''
# заменяем оба диапазона (снизу вверх), затем вставляем новый блок на место первого
lines[s2:e2 + 1] = []
lines[s1:e1 + 1] = new.split('\n')

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('literalsFromValue добавлена; literalsText/paramLiterals сжаты')
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
for sym in ('literalsFromValue', 'literalsText', 'paramLiterals'):
    print('  %-20s %d' % (sym, t.count(sym)))
