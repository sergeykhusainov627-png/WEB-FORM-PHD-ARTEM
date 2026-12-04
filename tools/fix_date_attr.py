import io, re, hashlib

FP = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(FP, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ---------- 1. атрибут дат: ID ("DAYS:01.01.2023") вместо NAME ("01 янв 2023") ----------
old = 'ZBUR_BEG=NAME;ZBUR_BEG_HIGH=NAME;ZBUR_END=NAME;ZBUR_END_HIGH=NAME;'
new = 'ZBUR_BEG=ID;ZBUR_BEG_HIGH=ID;ZBUR_END=ID;ZBUR_END_HIGH=ID;'
if old in t:
    t = t.replace(old, new, 1)
    log.append('paramAttrDefs: ZBUR_* -> атрибут ID (DAYS:01.01.2023)')

# ---------- 2. toIsoDate: разбор "DAYS:01.01.2023", "01.01.2023", "2023-01-01" ----------
m = re.search(r'\n\t/// <summary>Дата в ISO[\s\S]*?\n\tEnd Function toIsoDate;', t)
if m:
    new_func = '''
	/// <summary>
	/// 	Дата в ISO (YYYY-MM-DD). Понимает: 'DAYS:01.01.2023' (ID календаря),
	/// 	'01.01.2023', '1.1.2023', '2023-01-01', строки с временем.
	/// </summary>
	Function toIsoDate(value: String): String;
	Var
		s: String;
		parts: Array Of String;
		d, m, y: String;
		pos: Integer;
	Begin
		s := String.Trim(value);
		pos := s.IndexOf(":");
		If pos > 0 Then
			s := String.Trim(s.SubString(pos + 1, s.Length - pos - 1));
		End If;
		If s.Length > 10 Then
			s := s.SubString(0, 10);
		End If;
		If s.Length < 6 Then
			Return s;
		End If;
		If Not String.Contains(s, ".") Then
			Return s;
		End If;
		parts := s.Split(".");
		If parts.Length <> 3 Then
			Return s;
		End If;
		d := parts[0] As String;
		m := parts[1] As String;
		y := parts[2] As String;
		If d.Length = 1 Then
			d := "0" + d;
		End If;
		If m.Length = 1 Then
			m := "0" + m;
		End If;
		Return y + "-" + m + "-" + d;
	End Function toIsoDate;
'''
    t = t[:m.start()] + new_func + t[m.end():]
    log.append('toIsoDate: разбор ID вида DAYS:ДД.ММ.ГГГГ + ДД.ММ.ГГГГ + ГГГГ-ММ-ДД')

# ---------- 3. dateRangeFilterSql: приведение поля к тексту ----------
old_r = '''		If cntHigh = 0 Then
			Return "        AND " + field + " IN (:" + paramId + ")" + C_CRLF;
		End If;
		Return "        AND (" + field + " BETWEEN :" + paramId + " AND :" + highId + ")" + C_CRLF;'''
new_r = '''		If cntHigh = 0 Then
			Return "        AND CAST(" + field + " AS text) IN (:" + paramId + ")" + C_CRLF;
		End If;
		Return "        AND (CAST(" + field + " AS text) BETWEEN :" + paramId + " AND :" + highId + ")" + C_CRLF;'''
if old_r in t:
    t = t.replace(old_r, new_r, 1)
    log.append('dateRangeFilterSql: CAST(field AS text) — работает и для date, и для текстового поля')

io.open(FP, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(FP, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
