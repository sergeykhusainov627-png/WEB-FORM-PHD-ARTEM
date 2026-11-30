import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

# восстановить обязательное JOIN TBL_FAP_MULT TBL перед :DICT_JOINS
old = '\t\t+ "    :DICT_JOINS" + C_CRLF'
new = ('\t\t+ "    JOIN TBL_FAP_MULT TBL" + C_CRLF\n'
       '\t\t+ "      ON D.""KEY"" = TBL.KEY_CONNECT AND TBL.plant = D.plant AND TBL.year = D.calyear" + C_CRLF\n'
       '\t\t+ "    :DICT_JOINS" + C_CRLF')
if 'JOIN TBL_FAP_MULT TBL' not in t:
    t = t.replace(old, new, 1)
    print('восстановлен JOIN TBL_FAP_MULT TBL (факты) перед :DICT_JOINS')
else:
    print('JOIN TBL_FAP_MULT уже есть')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

lines = t.split('\n')
k = next(x for x, l in enumerate(lines) if 'FROM " + nsiTable(C_NSI_DICT_PHD_LEFT)' in l)
print()
print('=== src: FROM / JOIN / плейсхолдер ===')
for x in range(k, k + 5):
    print('%5d | %s' % (x + 1, lines[x].rstrip()[:140]))
