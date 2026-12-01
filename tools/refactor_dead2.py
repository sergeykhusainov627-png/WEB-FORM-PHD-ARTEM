import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

# ---------- 1. остаток отладочного вывода ----------
for k, l in enumerate(lines):
    if 'selectionsDebugText' in l:
        lines[k] = l.replace('TextArea1.Text := selectionsDebugText + text + C_CRLF + Hyperlink.Action;',
                             'TextArea1.Text := text + C_CRLF + Hyperlink.Action;')
        log.append('showFound: убран остаток selectionsDebugText')

# ---------- 2. analyticSetArray (мёртвая, 2 вхождения) ----------
i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Function analyticSetArray\b', l)), None)
if i is not None:
    j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Function analyticSetArray;', lines[k]))
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    del lines[s:j + 1]
    log.append('удалена analyticSetArray')

# ---------- 3. _codeIds ----------
removed = 0
for k in range(len(lines) - 1, -1, -1):
    l = lines[k]
    if re.search(r'\b_codeIds\b', l):
        del lines[k]
        removed += 1
if removed:
    log.append('удалён _codeIds (%d строк)' % removed)

# ---------- 4. extraPeriods ----------
removed = 0
for k in range(len(lines) - 1, -1, -1):
    l = lines[k]
    if re.search(r'\bextraPeriods\b', l):
        if re.search(r'extraPeriods\.(Add|Clear)|If IsNull\(extraPeriods\)|extraPeriods := New StringList|extraPeriods: StringList', l):
            del lines[k]
            removed += 1
if removed:
    log.append('удалён extraPeriods (%d строк)' % removed)

# ---------- 5. C_LINK_PARAMS ----------
for k in range(len(lines) - 1, -1, -1):
    if re.match(r'^\s*Const C_LINK_PARAMS = ', lines[k]):
        del lines[k]
        log.append('удалена Const C_LINK_PARAMS')

# ---------- 6. блок _sqlNames ----------
i = next((k for k, l in enumerate(lines) if '// Наименования всех столбцов результата' in l), None)
if i is not None:
    e = i
    while e < len(lines) and '_sqlNames := _sqlNames + _sqlExtraCaptions;' not in lines[e]:
        e += 1
    e += 1  # End If;
    del lines[i:e + 1]
    log.append('удалён блок _sqlNames')

# ---------- 7. _analyticNames / _sqlExtraCaptions / _sqlExtraNames / refsNames ----------
for name in ('_analyticNames', '_sqlExtraCaptions', '_sqlExtraNames', 'refsNames'):
    removed = 0
    for k in range(len(lines) - 1, -1, -1):
        l = lines[k]
        if re.search(r'\b' + name + r'\b', l):
            if re.search(name + r'\s*:\s*String;', l) or re.search(name + r'\s*:=\s*', l) or re.search(name + r'\s*\+', l) or 'IsEmpty' in l and name in l:
                del lines[k]
                removed += 1
    if removed:
        log.append('удалён %s (%d строк)' % (name, removed))

# ---------- 8. подстановка :EXTRA_NAMES ----------
for k in range(len(lines) - 1, -1, -1):
    if 'String.Replace(sql, ":EXTRA_NAMES"' in lines[k]:
        del lines[k]
        log.append('удалена подстановка :EXTRA_NAMES')

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('selectionsDebugText', 'analyticSetArray', '_codeIds', 'extraPeriods', '_sqlNames',
            '_analyticNames', '_sqlExtraCaptions', '_sqlExtraNames', 'refsNames', 'EXTRA_NAMES', 'C_LINK_PARAMS'):
    print('  %-22s осталось: %d' % (sym, len(re.findall(r'\b' + re.escape(sym) + r'\b', t))))
