import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

old = '''	Sub showFound(sql: String);
	Var
		text: String;
	Begin
		cnt := _sqlRowCount;'''
new = '''	Sub showFound(sql: String);
	Var
		text: String;
		cnt: Integer;
	Begin
		cnt := _sqlRowCount;'''
if old in t:
    t = t.replace(old, new, 1)
    print('объявлена переменная cnt в showFound')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
