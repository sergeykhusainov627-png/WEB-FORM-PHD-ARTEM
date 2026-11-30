import io, re

files = {
    'stand (работает)': r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (1).txt',
    'repo': r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore',
    'вторая форма': r'C:\Users\Manya\Downloads\WFRM_PRX_PKR_PLN (5).txt',
}

for title, path in files.items():
    try:
        t = io.open(path, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n')
    except Exception as e:
        print('=== %s: ошибка чтения %s ===' % (title, e))
        continue
    lines = t.split('\n')
    subs = [(i + 1, m.group(2)) for i, l in enumerate(lines)
            for m in [re.match(r'^\s*(Sub|Function)\s+(\w+)', l)] if m]
    print('=== %s ===' % title)
    print('  файл: %s' % path.split('\\')[-1])
    print('  строк: %d, процедур: %d' % (len(lines), len(subs)))
    print('  Const: %d; Class: %s' % (
        len(re.findall(r'^\s*Const\s+', t, re.M)),
        ', '.join(re.findall(r'^\s*Class\s+(\w+)', t, re.M)) or '—'))
    print('  ключевые приёмы:')
    for k in ('buildSql', 'applyReport', 'SafeGenerate', 'COpenHyperlink', 'CreateCommand', 'IDatabaseInstance',
              'nsiTable', 'String.Contains', 'paramLiterals', 'logLong', 'StringList', 'uiCreate', 'UiCreate',
              'IWebCheckBox', 'SetParamValue', 'Generate'):
        c = len(re.findall(k, t))
        if c:
            print('    %-20s %d' % (k, c))
    print()
