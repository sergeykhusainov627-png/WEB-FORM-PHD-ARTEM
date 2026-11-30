import io, re, hashlib

# ===== отчёт: убрать дубль строки и неиспользуемый pos =====
pr = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
r = io.open(pr, encoding='utf-8').read().replace('\r\n', '\n')
r = r.replace('\tsql := getParamText(Report, C_PARAM_SQL);\n\tsql := getParamText(Report, C_PARAM_SQL);',
              '\tsql := getParamText(Report, C_PARAM_SQL);', 1)
r = r.replace('\tsql: String;\n\tpos: Integer;\n', '\tsql: String;\n', 1)
r = r.replace('		// 1-я строка — технические имена столбцов (передаются формой в начале P_SQL через |)',
              '		// 1-я строка — технические имена столбцов (параметр отчёта P_TECH, через |)')
io.open(pr, 'w', encoding='utf-8', newline='').write(r.replace('\n', '\r\n'))
print('отчёт: дубль getParamText и pos удалены; строк:', r.count('\n') + 1,
      '; SHA-256:', hashlib.sha256(io.open(pr, 'rb').read()).hexdigest())

# ===== форма: косметика комментария =====
pf = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(pf, encoding='utf-8').read().replace('\r\n', '\n')
t = t.replace('			// тех.имена передаются первой строкой внутри P_SQL (без отдельного параметра отчёта)',
              '			// технические имена столбцов — отдельным параметром отчёта P_TECH')
io.open(pf, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
print('форма: комментарий обновлён; строк:', t.count('\n') + 1,
      '; SHA-256:', hashlib.sha256(io.open(pf, 'rb').read()).hexdigest())
