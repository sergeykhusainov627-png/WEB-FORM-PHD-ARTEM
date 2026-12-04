import io, re, hashlib

FP = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(FP, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ---------- 1. функция проверки «у фильтра есть значение» ----------
if 'Function filterHasValue' not in t:
    block = '''
	/// <summary>
	/// 	Есть ли у фильтра значение: отмечены элементы в комбо либо параметр ссылки непустой.
	/// 	Пустые фильтры в SQL не попадают вообще (ни условий, ни подзапросов).
	/// </summary>
	Function filterHasValue(paramId: String): Boolean;
	Var
		params: IHashtable;
		value: Variant;
	Begin
		If comboSelectionCount(paramId) > 0 Then
			Return True;
		End If;
		If IsNull(Hyperlink) Or IsNull(Hyperlink.ParameterManager) Then
			Return False;
		End If;
		params := Hyperlink.ParameterManager.Params;
		If IsNull(params) Or (Not params.Contains(paramId)) Then
			Return False;
		End If;
		value := params.Item(paramId);
		If IsNull(value) Then
			Return False;
		End If;
		Return Not (value As String).IsEmpty;
	End Function filterHasValue;
'''
    t = t.replace('\tFunction buildFilterSql: String;', block.lstrip('\n') + '\n\tFunction buildFilterSql: String;', 1)
    log.append('добавлена filterHasValue (значение из комбо или из параметров ссылки)')

# ---------- 2. buildFilterSql: пропуск пустых фильтров ----------
old = '''			If kind = "VALUE" Then
				Continue;
			End If;'''
new = '''			If kind = "VALUE" Then
				Continue;
			End If;
			If Not filterHasValue(paramId) Then
				Continue;
			End If;'''
if old in t and 'If Not filterHasValue(paramId) Then' not in t:
    t = t.replace(old, new, 1)
    log.append('buildFilterSql: пустые фильтры не попадают в SQL (ни условия, ни подзапросы)')

# ---------- 3. шаблон: CASE по статусу только когда режим включён ----------
old_t = '\t\t+ "        CASE WHEN COALESCE(:P_STATUS, \'0\') = \'1\' THEN COALESCE(zphd_stat, \'\') ELSE \'Итого\' END," + C_CRLF'
new_t = '\t\t+ "        :STATUS_GROUP," + C_CRLF'
if old_t in t:
    t = t.replace(old_t, new_t, 1)
    log.append('шаблон: CASE по статусу заменён подстановкой :STATUS_GROUP')

# ---------- 4. repl: STATUS_GROUP вместо P_STATUS ----------
old_r = '''		repl.Add("P_STATUS", "'" + _sqlStatus + "'");'''
new_r = '''		// группировка по статусу нужна только в режиме «выводить статус», иначе — константа
		If _sqlStatus = "1" Then
			repl.Add("STATUS_GROUP", "COALESCE(zphd_stat, '')");
		Else
			repl.Add("STATUS_GROUP", "'Итого'");
		End If;'''
if old_r in t:
    t = t.replace(old_r, new_r, 1)
    log.append('repl: STATUS_GROUP = COALESCE(zphd_stat) только при включённом статусе, иначе \'Итого\'')

io.open(FP, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(FP, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
