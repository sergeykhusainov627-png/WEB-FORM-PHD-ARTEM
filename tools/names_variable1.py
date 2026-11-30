import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ================= 1. Константа и переменные =================
if 'C_NAME_MARKER' not in t:
    m = re.search(r'^(\s*)Const C_TECH_MARKER = "[^"]*";[^\n]*$', t, re.M)
    t = t[:m.end()] + '\n' + m.group(1) + 'Const C_NAME_MARKER = "[NAME]";   // маркер строки наименований столбцов' + t[m.end():]
    log.append('C_NAME_MARKER')
if '_sqlNames' not in t:
    m = re.search(r'^(\s*)_analyticTech: String;\s*$', t, re.M)
    t = t[:m.end()] + '\n' + m.group(1) + '_sqlNames: String;\n' + m.group(1) + '_analyticNames: String;\n' + m.group(1) + '_sqlExtraCaptions: String;' + t[m.end():]
    log.append('_sqlNames/_analyticNames/_sqlExtraCaptions')

# ================= 2. Хелперы: добавляем список names =================
# сигнатуры
repl = [
    ('Sub addDim(cols, groups, tech: StringList; field, caption: String);',
     'Sub addDim(cols, groups, tech, names: StringList; field, caption: String);'),
    ('Sub addSum(cols, tech: StringList; expr, caption: String);',
     'Sub addSum(cols, tech, names: StringList; expr, caption: String);'),
    ('Sub addDimIf(cols, groups, tech: StringList; cb: IWebCheckBox; field, caption: String);',
     'Sub addDimIf(cols, groups, tech, names: StringList; cb: IWebCheckBox; field, caption: String);'),
    ('Sub addSumIf(cols, tech: StringList; cb: IWebCheckBox; expr, caption: String);',
     'Sub addSumIf(cols, tech, names: StringList; cb: IWebCheckBox; expr, caption: String);'),
    ('Sub addDimPair(cols, groups, tech: StringList; cb: IWebCheckBox; controlName: String);',
     'Sub addDimPair(cols, groups, tech, names: StringList; cb: IWebCheckBox; controlName: String);'),
    ('Sub fillColumns(cols, groups, tech: StringList);',
     'Sub fillColumns(cols, groups, tech, names: StringList);'),
]
for a, b in repl:
    if a in t:
        t = t.replace(a, b, 1)
        log.append('сигнатура: ' + a.split('(')[0].strip())

# тела: добавляем names.Add(caption)
t = t.replace('''		cols.Add(field + " AS """ + caption + """");
		groups.Add(field);
		tech.Add(field);''',
'''		cols.Add(field + " AS """ + caption + """");
		groups.Add(field);
		tech.Add(field);
		names.Add(caption);''', 1)
t = t.replace('''		cols.Add(expr + " AS """ + caption + """");
		tech.Add(expr);''',
'''		cols.Add(expr + " AS """ + caption + """");
		tech.Add(expr);
		names.Add(caption);''', 1)
# вызовы внутри хелперов
t = t.replace('addDim(cols, groups, tech, field, caption);', 'addDim(cols, groups, tech, names, field, caption);', 1)
t = t.replace('addSum(cols, tech, expr, caption);', 'addSum(cols, tech, names, expr, caption);', 1)
# addDimPair: подпись из текста чек-бокса
t = t.replace('''		addDim(cols, groups, tech, fld, fld);
		If (Not IsNull(CB_DISPLAY_CODE_ANALYT)) And CB_DISPLAY_CODE_ANALYT.Checked Then
			If String.Contains(C_NAME_FIELDS, "," + fld + "_name,") Then
				addDim(cols, groups, tech, fld + "_name", fld + "_name");
			End If;
		End If;''',
'''		caption := cb.Text;
		If caption.IsEmpty Then
			caption := fld;
		End If;
		addDim(cols, groups, tech, names, fld, caption);
		If (Not IsNull(CB_DISPLAY_CODE_ANALYT)) And CB_DISPLAY_CODE_ANALYT.Checked Then
			If String.Contains(C_NAME_FIELDS, "," + fld + "_name,") Then
				addDim(cols, groups, tech, names, fld + "_name", caption + " (наименование)");
			End If;
		End If;''', 1)
# объявить caption в addDimPair
t = t.replace('''	Sub addDimPair(cols, groups, tech, names: StringList; cb: IWebCheckBox; controlName: String);
	Var
		field, fld: String;''',
'''	Sub addDimPair(cols, groups, tech, names: StringList; cb: IWebCheckBox; controlName: String);
	Var
		field, fld, caption: String;''', 1)
# 76 вызовов fillColumns: добавить names
t = re.sub(r'\n(\t\taddDimPair\(cols, groups, tech, )(CB_\w+|B_\w+)(, "\w+"\);)',
           r'\n\1names, \2\3', t)
log.append('вызовы addDimPair: добавлен names (%d)' % len(re.findall(r'addDimPair\(cols, groups, tech, names,', t)))

# fillColumns: build внутри — заполнение names (в buildSql)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
