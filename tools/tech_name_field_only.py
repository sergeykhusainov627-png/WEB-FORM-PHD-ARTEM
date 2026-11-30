import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

old = '''	Sub addExtraColumn(exprs: StringList; names: StringList; techs: StringList; agg: String; cond: String; typeId: String; alias: String; name: String; extraFilter: String);
	Var
		filterCond: String;
	Begin
		filterCond := cond + " AND ztypeind = '" + typeId + "'";
		If Not extraFilter.IsEmpty Then
			filterCond := filterCond + " AND " + extraFilter;
		End If;
		exprs.Add(agg + " FILTER (WHERE " + filterCond + ") AS """ + alias + """");
		names.Add("""" + name + """");
		techs.Add(agg + " FILTER (WHERE " + filterCond + ")");
	End Sub addExtraColumn;'''

new = '''	Sub addExtraColumn(exprs: StringList; names: StringList; techs: StringList; agg: String; cond: String; typeId: String; alias: String; name: String; extraFilter: String);
	Var
		filterCond: String;
		techName: String;
		pos: Integer;
	Begin
		filterCond := cond + " AND ztypeind = '" + typeId + "'";
		If Not extraFilter.IsEmpty Then
			filterCond := filterCond + " AND " + extraFilter;
		End If;
		exprs.Add(agg + " FILTER (WHERE " + filterCond + ") AS """ + alias + """");
		names.Add("""" + name + """");
		// тех.имя параметра — только его поле, без условий выбора (period/ztypeind/KOROUND)
		techName := agg;
		pos := techName.IndexOf("(");
		If pos >= 0 Then
			techName := techName.SubString(pos + 1, techName.Length - pos - 2);
		End If;
		techs.Add(techName);
	End Sub addExtraColumn;'''

if old in t:
    t = t.replace(old, new, 1)
    print('addExtraColumn: тех.имя = только поле параметра (без FILTER/условий)')
else:
    print('ВНИМАНИЕ: addExtraColumn не найден в ожидаемом виде')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

lines = t.split('\n')
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Sub addExtraColumn', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Sub addExtraColumn', lines[k]))
for k in range(i, j + 1):
    print('%4d | %s' % (k + 1, lines[k].rstrip()[:120]))
