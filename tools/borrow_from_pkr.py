import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ---------- 1. Константа соединения ----------
if 'C_DB_ID' not in t:
    m = re.search(r'^(\s*)Const C_NSI_NAMESPACE_ID = "[^"]*";[^\n]*$', t, re.M)
    t = t[:m.end()] + '\n' + m.group(1) + 'Const C_DB_ID = "CONNECT_SNG_DB_BA_PHD";   // соединение для подсчёта строк результата' + t[m.end():]
    log.append('константа C_DB_ID')

# ---------- 2. Переменная для количества строк ----------
if '_sqlRowCount' not in t:
    t = t.replace('\t_sqlSqlLength: Integer;', '\t_sqlSqlLength: Integer;\n\t_sqlRowCount: Integer;', 1)
    log.append('переменная _sqlRowCount')

# ---------- 3. Хелперы getDatabase / countRowsCount ----------
helpers = '''
	/// <summary>Соединение с БД (для подсчёта строк собранного запроса)</summary>
	Function getDatabase: IDatabaseInstance;
	Var
		mb: IMetabase;
	Begin
		mb := MetabaseClass.Active;
		If IsNull(mb) Then
			Return Null;
		End If;
		Try
			Return mb.ItemById(C_DB_ID).Open(Null) As IDatabaseInstance;
		Except On E: Exception Do
			Try
				Return mb.ItemByIdNamespace(C_DB_ID, mb.GetObjectKeyById(C_NSI_NAMESPACE_ID)).Open(Null) As IDatabaseInstance;
			Except On E2: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] соединение не открыто: " + errText(E2));
				Return Null;
			End Try;
		End Try;
	End Function getDatabase;

	/// <summary>
	/// 	Считает количество строк, которое вернёт собранный SQL (данные не выгружаются).
	/// 	Возвращает -1, если посчитать не удалось.
	/// </summary>
	Function countRows(sql: String): Integer;
	Var
		dbIns: IDatabaseInstance;
		cmd: IDalCommand;
		cur: IDalCursor;
		countSql: String;
		res: Integer;
	Begin
		res := -1;
		If sql.IsEmpty Then
			Return res;
		End If;
		dbIns := getDatabase;
		If IsNull(dbIns) Then
			Return res;
		End If;
		countSql := "SELECT COUNT(*) AS CNT FROM (" + String.Replace(sql, ";", " ") + ") q";
		Try
			cmd := dbIns.Connection.CreateCommand(countSql);
			cur := cmd.CreateCursor;
			Try
				If Not cur.Eof Then
					Try
						res := cur.Fields.Item(0).Value As Integer;
					Except On E1: Exception Do
						Debug.WriteLine("[АнализТЭП/форма] countRows (значение): " + errText(E1));
						res := -1;
					End Try;
				End If;
			Except On E2: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] countRows (курсор): " + errText(E2));
				res := -1;
			End Try;
			Try
				cur.Close;
			Except On E3: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] countRows (close cursor): " + errText(E3));
			End Try;
			Try
				cmd.Close;
			Except On E4: Exception Do
				Debug.WriteLine("[АнализТЭП/форма] countRows (close cmd): " + errText(E4));
			End Try;
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] countRows: " + errText(E));
			res := -1;
		End Try;
		Return res;
	End Function countRows;

	/// <summary>Показывает в TextArea1 количество найденных строк и ссылку на отчёт</summary>
	Sub showFound(sql: String);
	Var
		text: String;
	Begin
		cnt := _sqlRowCount;
		If cnt < 0 Then
			text := "Строк в результате: не удалось подсчитать";
		Else
			text := "Строк в результате: " + cnt.ToString;
		End If;
		If Not IsNull(TextArea1) Then
			TextArea1.Text := text + C_CRLF + Hyperlink.Action;
		End If;
		Debug.WriteLine("[АнализТЭП/форма] " + text);
	End Sub showFound;
'''
if 'Function countRows' not in t:
    m = re.search(r'\n\s*End Class\s+ANALIZ_TEP_FORM_ON_SHOW;', t)
    t = t[:m.start()] + '\n' + helpers + t[m.start():]
    log.append('добавлены getDatabase / countRows / showFound')

# ---------- 4. SafeGenerate: подсчёт строк ----------
old_sg = re.search(r'\n\tSub SafeGenerate;\n[\s\S]*?\n\tEnd Sub SafeGenerate;', t)
new_sg = '''
	Sub SafeGenerate;
	Var
		sql: String;
	Begin
		Try
			sql := buildSql;
			_sqlSqlLength := sql.Length;
			_sqlRowCount := countRows(sql);
			Hyperlink.SetParamValue(C_PARAM_P_SQL, sql);
			Hyperlink.Generate;
			showFound(sql);
			If _sqlRowCount = 0 Then
				logRecord(C_LOG_OP_FORM, False, C_ANALYZ_TEP_REP_ID, "PRX_ANALYSIS_TEP",
					"по выбранным условиям данных нет (0 строк)");
			End If;
			logRecord(C_LOG_OP_FORM, True, C_ANALYZ_TEP_REP_ID, "PRX_ANALYSIS_TEP",
				"ссылка сгенерирована; длина SQL: " + _sqlSqlLength.ToString + " симв., строк в результате: " + _sqlRowCount.ToString);
		Except On E: Exception Do
			showError("не удалось сгенерировать ссылку", E);
		End Try;
	End Sub SafeGenerate;'''
if old_sg:
    t = t[:old_sg.start()] + new_sg + t[old_sg.end():]
    log.append('SafeGenerate: подсчёт строк + вывод количества + запись в журнал')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
