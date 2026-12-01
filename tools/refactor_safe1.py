import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

def proc_range(name):
    i = None
    for k, l in enumerate(lines):
        if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l):
            i = k
            break
    if i is None:
        return None
    j = i
    while j < len(lines) and not re.match(r'^\s*End\s+(Sub|Function)\s+' + name + r';', lines[j]):
        j += 1
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    return s, j

def del_block(start_marker, end_marker):
    s = next((k for k, l in enumerate(lines) if start_marker in l), None)
    if s is None:
        return False
    e = next((k for k in range(s, len(lines)) if end_marker in lines[k]), None)
    if e is None:
        return False
    del lines[s:e + 1]
    return True

# 1) остаток отладочного вывода в showFound
for k, l in enumerate(lines):
    if 'selectionsDebugText' in l:
        lines[k] = re.sub(r'TextArea1\.Text := selectionsDebugText \+ text \+ C_CRLF \+ Hyperlink\.Action;',
                          'TextArea1.Text := text + C_CRLF + Hyperlink.Action;', l)
        log.append('showFound: убран selectionsDebugText')
        break

# 2) удалить функции отладки отметок
for name in ('selectionDebugText', 'selectionsDebugText'):
    rng = proc_range(name)
    if rng:
        s, e = rng
        del lines[s:e + 1]
        log.append('удалена ' + name)

# 3) удалить analyticSetArray
rng = proc_range('analyticSetArray')
if rng:
    s, e = rng
    del lines[s:e + 1]
    log.append('удалена analyticSetArray')

# 4) удалить блок _sqlNames (целиком: If...End If)
if del_block('// Наименования всех столбцов результата', '_sqlNames := _sqlNames + _sqlExtraCaptions;'):
    # удалить оставшиеся End If; этого блока
    i = next((k for k, l in enumerate(lines) if '_sqlNames := _sqlNames + _sqlExtraCaptions;' in l), None)
    log.append('удалён блок _sqlNames')

# 5) удалить блок _sqlExtraNames (If...End If + replace)
if del_block('If _sqlExtraNames.IsEmpty Then', '_sqlExtraNames := """'):
    # удалить End If; сразу после
    log.append('удалён блок _sqlExtraNames')

# 6) удалить подстановку :EXTRA_NAMES
lines = [l for l in lines if 'String.Replace(sql, ":EXTRA_NAMES"' not in l]

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('selectionsDebugText', 'analyticSetArray', '_sqlNames', '_sqlExtraNames', 'EXTRA_NAMES'):
    print('  %-20s %d' % (sym, len(re.findall(r'\b' + re.escape(sym) + r'\b', t))))
