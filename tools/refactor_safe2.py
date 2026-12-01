import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

def drop(pred):
    """Удаляет строки по предикату (с конца)."""
    n = 0
    for k in range(len(lines) - 1, -1, -1):
        if pred(lines[k]):
            del lines[k]
            n += 1
    return n

# 1) объявления мёртвых переменных
n = drop(lambda l: re.match(r'^\s*(_sqlNames|_analyticNames|_sqlExtraCaptions|_sqlExtraNames|_codeIds|extraPeriods)\s*:\s*\w+;\s*$', l))
log.append('удалены объявления мёртвых переменных: %d' % n)

# 2) присваивания этим переменным
n = drop(lambda l: re.search(r'^\s*(_analyticNames|_sqlExtraCaptions|_sqlExtraNames)\s*:=', l))
log.append('удалены присваивания: %d' % n)

# 3) _codeIds: инициализация и Add
n = drop(lambda l: re.search(r'\b_codeIds\s*:=|\b_codeIds\.Add\(', l))
log.append('удалён _codeIds (init/Add): %d' % n)

# 4) extraPeriods: Add / Clear / блок IsNull
n = drop(lambda l: re.search(r'\bextraPeriods\.(Add|Clear)\b', l))
log.append('удалены extraPeriods.Add/Clear: %d' % n)
# блок If IsNull(extraPeriods) ... End If;
s = next((k for k, l in enumerate(lines) if 'If IsNull(extraPeriods) Then' in l), None)
if s is not None and 'End If;' in lines[s + 2]:
    del lines[s:s + 3]
    log.append('удалён блок If IsNull(extraPeriods)')

# 5) refsNames
n = 0
for k in range(len(lines) - 1, -1, -1):
    l = lines[k]
    if re.search(r'\brefsNames\s*:=', l) or re.search(r'^\s*refsNames, extraCaps: String;', l):
        if 'refsNames, extraCaps: String;' in l:
            lines[k] = l.replace('refsNames, extraCaps: String;', 'extraCaps: String;')
        else:
            del lines[k]
        n += 1
log.append('удалён refsNames: %d' % n)

# 6) C_LINK_PARAMS
n = drop(lambda l: re.match(r'^\s*Const C_LINK_PARAMS = ', l))
log.append('удалена Const C_LINK_PARAMS: %d' % n)

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('_sqlNames', '_analyticNames', '_sqlExtraCaptions', '_sqlExtraNames', '_codeIds',
            'extraPeriods', 'refsNames', 'C_LINK_PARAMS'):
    print('  %-20s %d' % (sym, len(re.findall(r'\b' + re.escape(sym) + r'\b', t))))
