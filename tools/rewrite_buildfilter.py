import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

m = re.search(r'\n\tFunction buildFilterSql: String;[\s\S]*?\n\tEnd Function buildFilterSql;', t)
if not m:
    print('buildFilterSql не найдена')
    raise SystemExit(1)

new = '''
	/// <summary>Условие по виду деятельности: код показателя из RDSD_INDS с отметкой ACTVTS</summary>
	Function dictFilterSql(paramId: String): String;
	Begin
		Return "        AND (D.ZLIB_INDC IN (SELECT i.CODE FROM " + nsiTable(C_NSI_RDSD_INDS)
			+ " i WHERE i.ACTVTS IN (:" + paramId + "))" + C_CRLF
			+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
	End Function dictFilterSql;

	/// <summary>Условие по формам отчётов: существует форма ZF_NUMB для показателя/года/СП</summary>
	Function formFilterSql(paramId: String): String;
	Begin
		Return "        AND (EXISTS (SELECT 1 FROM TBL_ZIDNFORM f WHERE f.ZLIB_INDC = D.zlib_indc"
			+ " AND f.GJAHR = D.calyear AND f.PLANT = D.plant AND f.ZF_NUMB IN (:" + paramId + "))" + C_CRLF
			+ "                OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
	End Function formFilterSql;

	/// <summary>Декларативная сборка блока фильтров по C_FILTERS (виды: IN / DATE / LIKE / DICT / FORM)</summary>
	Function buildFilterSql: String;
	Var
		defs: Array Of String;
		parts: Array Of String;
		i: Integer;
		res, entry, field, paramId, kind: String;
	Begin
		res := "";
		defs := filtersDefs.Split(";");
		For i := 0 To defs.Length - 1 Do
			entry := String.Trim(defs[i] As String);
			If entry.IsEmpty Then
				Continue;
			End If;
			parts := entry.Split("|");
			If parts.Length < 2 Then
				Continue;
			End If;
			field := parts[0] As String;
			paramId := parts[1] As String;
			kind := "IN";
			If parts.Length > 2 Then
				kind := parts[2] As String;
			End If;
			If kind = "DICT" Then
				res := res + dictFilterSql(paramId);
			Else
				If kind = "FORM" Then
					res := res + formFilterSql(paramId);
				Else
					If kind = "DATE" Then
						res := res + "        AND (TO_DATE(" + field + ", 'YYYY-MM-DD')" + C_CRLF
							+ "                IN (TO_DATE(:" + paramId + ", 'YYYY-MM-DD')) OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
					Else
						If kind = "LIKE" Then
							res := res + "        AND (" + field + " ILIKE '%' || :" + paramId + " || '%' OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
						Else
							res := res + "        AND (" + field + " IN (:" + paramId + ") OR COALESCE(:" + paramId + ",'')='')" + C_CRLF;
						End If;
					End If;
				End If;
			End If;
		End For;
		Return res;
	End Function buildFilterSql;
'''

t = t[:m.start()] + new + t[m.end():]
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('buildFilterSql переписан: виды IN / DATE / LIKE / DICT / FORM')
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
