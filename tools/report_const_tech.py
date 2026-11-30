import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

if 'C_PARAM_TECH' not in t.split('Class RepEvents')[0]:
    m = re.search(r'^\tC_PARAM_SQL = "P_SQL";[^\n]*$', t, re.M)
    if m:
        t = t[:m.end()] + '\n\tC_PARAM_TECH = "P_TECH";   // технические имена столбцов через |' + t[m.end():]
        print('добавлена константа C_PARAM_TECH')
    else:
        print('ВНИМАНИЕ: строка C_PARAM_SQL не найдена')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
print('C_PARAM_TECH:', t.count('C_PARAM_TECH'))
