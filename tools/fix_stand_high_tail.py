import io, hashlib, os

src = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (2).txt'
dst = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (2) fixed.txt'

t = io.open(src, encoding='utf-8').read().replace('\r\n', '\n')

old = '''		For i := 0 To defs.Length - 1 Do
			entry := String.Trim(defs[i] As String);
			If entry.IsEmpty Then
				Continue;
			End If;
			parts := entry.Split("|");
			If parts.Length < 2 Then
				Continue;
			End If;
			tempId := parts[1] As String;
			tempKind := "IN";
			If parts.Length > 2 Then
				tempKind := parts[2] As String;
			End If;
			If (tempKind = "DATEPAIR") Or (tempKind = "VALUE") Then
				tempText := dateLiteralsText(tempId);
			Else
				tempText := literalsText(paramValues(tempId));
			End If;
			If tempText = "''" Then
				tempText := paramLiterals(params, tempId);
			End If;
			If tempText <> "''" Then
				logRecord(C_LOG_OP_FORM, True, "", "", "фильтр " + tempId + " = " + tempText);
			End If;
			sql := String.Replace(sql, ":" + tempId, tempText);
		End For;'''

new = '''		subIds := New String[defs.Length];
		subTexts := New String[defs.Length];
		subCount := 0;
		For i := 0 To defs.Length - 1 Do
			entry := String.Trim(defs[i] As String);
			If entry.IsEmpty Then
				Continue;
			End If;
			parts := entry.Split("|");
			If parts.Length < 2 Then
				Continue;
			End If;
			tempId := parts[1] As String;
			tempKind := "IN";
			If parts.Length > 2 Then
				tempKind := parts[2] As String;
			End If;
			If (tempKind = "DATEPAIR") Or (tempKind = "VALUE") Then
				tempText := dateLiteralsText(tempId);
			Else
				tempText := literalsText(paramValues(tempId));
			End If;
			If tempText = "''" Then
				tempText := paramLiterals(params, tempId);
			End If;
			If tempText <> "''" Then
				logRecord(C_LOG_OP_FORM, True, "", "", "фильтр " + tempId + " = " + tempText);
			End If;
			subIds[subCount] := tempId;
			subTexts[subCount] := tempText;
			subCount := subCount + 1;
		End For;
		// подстановка — от длинных идентификаторов к коротким:
		// иначе :ZBUR_BEG заменит префикс в :ZBUR_BEG_HIGH и останется хвост _HIGH
		For i := 0 To subCount - 2 Do
			For i2 := i + 1 To subCount - 1 Do
				If (subIds[i] As String).Length < (subIds[i2] As String).Length Then
					tempId := subIds[i] As String;
					subIds[i] := subIds[i2];
					subIds[i2] := tempId;
					tempText := subTexts[i] As String;
					subTexts[i] := subTexts[i2];
					subTexts[i2] := tempText;
				End If;
			End For;
		End For;
		For i := 0 To subCount - 1 Do
			sql := String.Replace(sql, ":" + (subIds[i] As String), subTexts[i] As String);
		End For;'''

if old not in t:
    raise SystemExit('Цикл подстановки не найден в модуле со стенда')
t = t.replace(old, new, 1)

old_v = '\t\tsql, tempId, tempText, tempKind, refCols, baseCols: String;\n\t\tsqlLines: Array Of String;\n\t\tdefs, parts: Array Of String;'
new_v = '\t\tsql, tempId, tempText, tempKind, refCols, baseCols: String;\n\t\tsqlLines: Array Of String;\n\t\tdefs, parts, subIds, subTexts: Array Of String;\n\t\tsubCount: Integer;'
if old_v in t:
    t = t.replace(old_v, new_v, 1)
else:
    raise SystemExit('Var-блок buildSql не найден')



io.open(dst, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(dst, 'rb').read()
print('сохранено:', dst)
print('строк:', t.count('\n') + 1, '; байт:', len(b))
print('SHA-256:', hashlib.sha256(b).hexdigest())
print('CRC: заменено loop + var + colon =', 'ok')

