import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# 1) хелпер: базовые поля src уже выбираются отдельно
if 'Function isSrcBaseField' not in t:
    func = '''
	/// <summary>Базовые поля src (выбираются в src отдельно — не дублировать из аналитик)</summary>
	Function isSrcBaseField(fld: String): Boolean;
	Begin
		If fld = "plant" Then
			Return True;
		End If;
		If fld = "calyear" Then
			Return True;
		End If;
		If fld = "zlib_indc" Then
			Return True;
		End If;
		If fld = "ztypeind" Then
			Return True;
		End If;
		If fld = "zlib_infs" Then
			Return True;
		End If;
		Return False;
	End Function isSrcBaseField;
'''
    m = re.search(r'\n\s*End Class\s+ANALIZ_TEP_FORM_ON_SHOW;', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлена isSrcBaseField')

# 2) в сборке srcD пропускать базовые поля
old = '''			Else
				srcD := srcD + "           D." + fld + " AS " + fld + "," + C_CRLF;
			End If;'''
new = '''			Else
				If Not isSrcBaseField(fld) Then
					srcD := srcD + "           D." + fld + " AS " + fld + "," + C_CRLF;
				End If;
			End If;'''
if old in t:
    t = t.replace(old, new, 1)
    log.append('srcD: базовые поля (plant/calyear/zlib_indc/ztypeind/zlib_infs) не дублируются')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

lines = t.split('\n')
i = next(k for k, l in enumerate(lines) if 'srcD := "";' in l)
print()
print('=== сборка srcD ===')
for k in range(i, i + 18):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:125]))
