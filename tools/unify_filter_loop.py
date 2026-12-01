import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# заменить цикл по C_FILTER_PARAMS на цикл по filtersDefs (единый декларативный список)
m = re.search(r'\t\tTry\n\t\t\tIf Not IsNull\(Hyperlink\.ParameterManager\) Then\n[\s\S]*?\n\t\tEnd Try;\n', t)
print('блок фильтров найден:', bool(m))
if m:
    new = '''		// фильтры: единый декларативный список (filtersDefs) — и для SQL, и для значений
		defs := filtersDefs.Split(";");
		params := Hyperlink.ParameterManager.Params;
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
			tempText := literalsText(paramValues(tempId));
			If tempText = "''" Then
				tempText := paramLiterals(params, tempId);
			End If;
			If tempText <> "''" Then
				logRecord(C_LOG_OP_FORM, True, "", "", "фильтр " + tempId + " = " + tempText);
			End If;
			sql := String.Replace(sql, ":" + tempId, tempText);
		End For;
'''
    t = t[:m.start()] + new + t[m.end():]
    log.append('цикл фильтров: по filtersDefs вместо C_FILTER_PARAMS')

# объявить defs/parts/entry в buildSql
if 'defs, parts: Array Of String;' not in t:
    t = t.replace('\t\tsqlLines: Array Of String;', '\t\tsqlLines: Array Of String;\n\t\tdefs, parts: Array Of String;\n\t\tentry: String;', 1)
    log.append('переменные defs/parts/entry в buildSql')

# убрать C_FILTER_PARAMS, если больше не используется
cnt = len(re.findall(r'\bC_FILTER_PARAMS\b', t))
if cnt == 1:
    t = re.sub(r'\n\s*Const C_FILTER_PARAMS = [^\n]*', '', t, count=1)
    log.append('удалена Const C_FILTER_PARAMS (заменена filtersDefs)')
else:
    print('C_FILTER_PARAMS вхождений:', cnt)

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
