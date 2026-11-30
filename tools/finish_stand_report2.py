import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# 1) функции с однострочным Try Return ...; Except ... Return ...; End Try;
fixes = [
    ('	Try Return cur.Fields.Count; Except On E: Exception Do Return 0; End Try;',
     '	Try\n\t\tReturn cur.Fields.Count;\n\tExcept On E: Exception Do\n\t\tReturn 0;\n\tEnd Try;'),
    ('	Try Return cur.Fields.Item(index).Name As String; Except On E: Exception Do Return ""; End Try;',
     '	Try\n\t\tReturn cur.Fields.Item(index).Name As String;\n\tExcept On E: Exception Do\n\t\tReturn "";\n\tEnd Try;'),
    ('	Try Return cur.Fields.Item(index).Value; Except On E: Exception Do Return Null; End Try;',
     '	Try\n\t\tReturn cur.Fields.Item(index).Value;\n\tExcept On E: Exception Do\n\t\tReturn Null;\n\tEnd Try;'),
]
for old, new in fixes:
    if old in t:
        t = t.replace(old, new, 1)
        log.append('раскрыт Try Return: ' + old.strip()[:45])

# 2) If success Then vals[3] := 1; Else vals[3] := 0; End If;
old_if = '		If success Then vals[3] := 1; Else vals[3] := 0; End If;'
new_if = '''		If success Then
			vals[3] := 1;
		Else
			vals[3] := 0;
		End If;'''
if old_if in t:
    t = t.replace(old_if, new_if, 1)
    log.append('раскрыт If success/Else')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
