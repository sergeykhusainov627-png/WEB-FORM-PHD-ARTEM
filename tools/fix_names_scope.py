import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# 1) buildExtraFields: вернуть names (список алиасов SQL)
old1 = '\t\texprs := New StringList.Create;\n\t\tcaptions := New StringList.Create;\n\t\ttechs := New StringList.Create;'
new1 = '\t\texprs := New StringList.Create;\n\t\tnames := New StringList.Create;\n\t\ttechs := New StringList.Create;'
if old1 in t:
    t = t.replace(old1, new1, 1)
    log.append('buildExtraFields: names := New StringList.Create')

# 2) buildSql: names -> captions
old2 = '\t\ttechs := New StringList.Create;\n\t\tnames := New StringList.Create;\n\t\tfillColumns(cols, groups, techs, captions);'
new2 = '\t\ttechs := New StringList.Create;\n\t\tcaptions := New StringList.Create;\n\t\tfillColumns(cols, groups, techs, captions);'
if old2 in t:
    t = t.replace(old2, new2, 1)
    log.append('buildSql: captions := New StringList.Create')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

lines = t.split('\n')
print()
print('=== контроль ===')
for k, l in enumerate(lines, 1):
    if re.search(r'(names|captions) := New StringList\.Create', l):
        print('%5d | %s' % (k, l.strip()[:110]))
