import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

# найти блок фильтров в шаблоне: строки с 'AND (' / 'AND (' + ':PARAM'
start = next(k for k, l in enumerate(lines) if 'WHERE D.IS_TEMPORARY = 2' in l)
end = next(k for k in range(start, len(lines)) if 'Main_Data AS (' in lines[k])
print('блок WHERE: строки %d..%d (%d строк)' % (start + 1, end, end - start))
print()
filters = []
for k in range(start, end):
    l = lines[k]
    m = re.search(r'"\s*(AND \(.*?:([A-Z_0-9]+).*)\)"\s*\+ C_CRLF', l)
    if m:
        filters.append((m.group(2), m.group(1)))
        print('%5d | %s' % (k + 1, m.group(1)[:130]))
print()
print('всего фильтров:', len(filters))
print('уникальные параметры:', [f[0] for f in filters])
