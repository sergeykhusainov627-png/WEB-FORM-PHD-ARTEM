import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

# удалить устаревшее объявление names: Array Of String; в buildSql (осталось от analyticSetArray)
old = '\n\t\tnames: Array Of String;\n'
if old in t:
    t = t.replace(old, '\n', 1)
    print('удалено устаревшее names: Array Of String; в buildSql')

# переименовать names -> captions в buildSql (чтобы не путать со списком имён справочников)
t = t.replace('\t\tcols, groups, techs, names: StringList;', '\t\tcols, groups, techs, captions: StringList;', 1)
t = t.replace('\t\tnames := New StringList.Create;', '\t\tcaptions := New StringList.Create;', 1)
t = t.replace('\t\tfillColumns(cols, groups, techs, names);', '\t\tfillColumns(cols, groups, techs, captions);', 1)
t = t.replace('_analyticNames := listTextSep(names, "|");', '_analyticNames := listTextSep(captions, "|");', 1)
t = t.replace('addDim(cols, groups, techs, names, "zlib_indc", "Код показателя");', 'addDim(cols, groups, techs, captions, "zlib_indc", "Код показателя");')
t = t.replace('addDim(cols, groups, techs, names, "calyear", "Год");', 'addDim(cols, groups, techs, captions, "calyear", "Год");')
t = t.replace('addDim(cols, groups, techs, names, "plant", "СП");', 'addDim(cols, groups, techs, captions, "plant", "СП");')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())

lines = t.split('\n')
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Function buildSql', l))
print()
print('=== buildSql Var ===')
for k in range(i, i + 16):
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:120]))
