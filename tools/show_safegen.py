import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
print('строк:', len(lines))
for name in ('SafeGenerate', 'buildSql', 'errText', 'setField', 'applyReport'):
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    print('%-14s %s' % (name, ('стр.' + str(i + 1)) if i is not None else 'НЕ НАЙДЕНО'))
    if name == 'SafeGenerate' and i is not None:
        j = i
        while j < len(lines) and not re.match(r'^\s*End Sub SafeGenerate', lines[j]):
            j += 1
        for k in range(i, j + 1):
            print('%5d | %s' % (k + 1, lines[k].rstrip()[:120]))
print()
print('=== getDatabase / C_DB_ID / countRows / TextArea1 ===')
for k in ('getDatabase', 'C_DB_ID', 'countRows', 'TextArea1', 'CONNECT_SNG_DB'):
    print('  %-16s %d' % (k, len(re.findall(k, '\n'.join(lines)))))
