import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. addExtraColumn: параметр techs ============
m = re.search(r'\n\tSub addExtraColumn\([^\n]*\n[\s\S]*?\n\tEnd Sub addExtraColumn;', t)
if m and 'techs: StringList' not in m.group(0):
    new = '''
	Sub addExtraColumn(exprs: StringList; names: StringList; techs: StringList; agg: String; cond: String; typeId: String; alias: String; name: String; extraFilter: String);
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
    t = t[:m.start()] + new + t[m.end():]
    log.append('addExtraColumn: параметр techs')

# ============ 2. addExtraForType: передача techs ============
m = re.search(r'\n\tSub addExtraForType\([^\n]*\n[\s\S]*?\n\tEnd Sub addExtraForType;', t)
if m and 'techs: StringList' not in m.group(0).split('\n')[1]:
    body = m.group(0)
    body = body.replace('Sub addExtraForType(exprs: StringList; names: StringList;',
                        'Sub addExtraForType(exprs: StringList; names: StringList; techs: StringList;')
    body = re.sub(r'addExtraColumn\(exprs, names, ', 'addExtraColumn(exprs, names, techs, ', body)
    t = t[:m.start()] + body + t[m.end():]
    log.append('addExtraForType: передаёт techs')

# ============ 3. buildExtraFields: techs + _sqlExtraTech ============
t2 = t.replace('\t\texprs, names: StringList;', '\t\texprs, names, techs: StringList;', 1)
if t2 != t:
    t = t2
    log.append('buildExtraFields: объявлен techs')
t2 = re.sub(r'\n(\t\texprs := New StringList\.Create;)\n(\t\tnames := New StringList\.Create;)\n',
            r'\n\1\n\2\n\t\ttechs := New StringList.Create;\n', t, count=1)
if t2 != t:
    t = t2
    log.append('buildExtraFields: создан techs')
t2 = re.sub(r'addExtraForTypes\(exprs, names, hasStatus\);', 'addExtraForTypes(exprs, names, techs, hasStatus);', t, count=1)
if t2 != t:
    t = t2
    log.append('buildExtraFields: addExtraForTypes с techs')
t2 = re.sub(r'addExtraForType\(exprs, names, C_DEFAULT_TYPE_IND,', 'addExtraForType(exprs, names, techs, C_DEFAULT_TYPE_IND,', t, count=1)
if t2 != t:
    t = t2
    log.append('buildExtraFields: fallback addExtraForType с techs')
t2 = re.sub(r'(\t\t_sqlExtraFields := listTextSep\(exprs, ", "\);)\n',
            r'\1\n\t\t_sqlExtraTech := listTextSep(techs, "|");\n', t, count=1)
if t2 != t:
    t = t2
    log.append('buildExtraFields: _sqlExtraTech')

# ============ 4. addExtraForTypes: параметр techs ============
m = re.search(r'\n\tSub addExtraForTypes\([^\n]*\n[\s\S]*?\n\tEnd Sub addExtraForTypes;', t)
if m and 'techs: StringList' not in m.group(0).split('\n')[1]:
    body = m.group(0)
    body = body.replace('Sub addExtraForTypes(exprs: StringList; names: StringList;',
                        'Sub addExtraForTypes(exprs: StringList; names: StringList; techs: StringList;')
    body = body.replace('addExtraForType(exprs, names, code, title, hasStatus);',
                        'addExtraForType(exprs, names, techs, code, title, hasStatus);')
    t = t[:m.start()] + body + t[m.end():]
    log.append('addExtraForTypes: передаёт techs')

# ============ 5. Справочные колонки: тех.имена ============
m = re.search(r'(// Справочные колонки[^\n]*\n)([\s\S]*?)(\t\tsql := String\.Replace\(sql, ":REF_COLUMNS", refCols\);)', t)
if m and 'refsTech' not in m.group(2):
    refs_block = m.group(2)
    # в каждом блоке добавляем tech
    refs_block = refs_block.replace(
        'refCols := refCols + "        (SELECT t.ACTVTS FROM "',
        'refsTech := refsTech + "|ACTVTS";\n\t\t\trefCols := refCols + "        (SELECT t.ACTVTS FROM "')
    refs_block = refs_block.replace(
        'refCols := refCols + "        (SELECT t.SNAME FROM "',
        'refsTech := refsTech + "|SNAME";\n\t\t\trefCols := refCols + "        (SELECT t.SNAME FROM "')
    refs_block = refs_block.replace(
        'refCols := refCols + "        (SELECT f.forms_text FROM ',
        'refsTech := refsTech + "|forms_text";\n\t\t\trefCols := refCols + "        (SELECT f.forms_text FROM ')
    t = t[:m.start(2)] + refs_block + t[m.end(2):]
    log.append('refsTech: тех.имена справочных колонок')
t2 = t.replace('\t\trefCols := "";', '\t\trefCols := "";\n\t\trefsTech := "";', 1)
if t2 != t:
    t = t2
    log.append('инициализация refsTech')

# ============ 6. Сборка _sqlTech и передача P_TECH ============
if '_sqlTech := ' not in t:
    anchor = '\t\tsql := String.Replace(sql, ":REF_COLUMNS", refCols);'
    block = anchor + '''

		// Технические имена всех столбцов результата (для первой строки листа в отчёте)
		_sqlTech := _analyticTech;
		If Not String.Trim(refsTech).IsEmpty Then
			_sqlTech := _sqlTech + String.Replace(refsTech, "|", "|");
		End If;
		If Not _sqlExtraTech.IsEmpty Then
			_sqlTech := _sqlTech + "|" + _sqlExtraTech;
		End If;'''
    t = t.replace(anchor, block, 1)
    log.append('сборка _sqlTech')

old_sg = '\t\t\tHyperlink.SetParamValue(C_PARAM_P_SQL, sql);'
new_sg = '\t\t\tHyperlink.SetParamValue(C_PARAM_P_SQL, sql);\n\t\t\tHyperlink.SetParamValue(C_PARAM_P_TECH, _sqlTech);'
if old_sg in t and 'C_PARAM_P_TECH' in t and 'SetParamValue(C_PARAM_P_TECH' not in t:
    t = t.replace(old_sg, new_sg, 1)
    log.append('SafeGenerate: передача P_TECH')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
