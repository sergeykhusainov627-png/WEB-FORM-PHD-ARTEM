import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

def find_proc(name):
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
    return i, j

def remove_range(s, e):
    del lines[s:e + 1]

# ============ 1. исправить остаток отладочного вывода ============
for k, l in enumerate(lines):
    if 'selectionsDebugText' in l:
        lines[k] = l.replace('TextArea1.Text := selectionsDebugText + text + C_CRLF + Hyperlink.Action;',
                             'TextArea1.Text := text + C_CRLF + Hyperlink.Action;')
        log.append('showFound: убран остаток selectionsDebugText (строка %d)' % (k + 1))
        break

# ============ 2. удалить analyticSetArray ============
rng = find_proc('analyticSetArray')
if rng:
    s, e = rng
    # захватить предшествующий ///-комментарий
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    remove_range(s, e)
    log.append('удалена analyticSetArray (мёртвый код)')

# ============ 3. удалить блок _sqlNames (намиенования больше не передаются) ============
rng = None
for k, l in enumerate(lines):
    if '// Наименования всех столбцов результата' in l:
        rng = k
        break
if rng is not None:
    e = rng
    while e < len(lines) and '_sqlNames := _sqlNames + _sqlExtraCaptions;' not in lines[e]:
        e += 1
    remove_range(rng, e)
    log.append('удалён блок сборки _sqlNames')

# ============ 4. удалить блок _sqlExtraNames / :EXTRA_NAMES ============
rng = None
for k, l in enumerate(lines):
    if 'If _sqlExtraNames.IsEmpty Then' in l:
        rng = k
        break
if rng is not None:
    s = rng
    while s > 0 and '// Служебные значения параметров' in lines[s - 1]:
        s -= 1
    e = rng
    while e < len(lines) and '_sqlExtraNames := """' not in lines[e]:
        e += 1
    e += 1  # End If;
    remove_range(s, e)
    log.append('удалён блок _sqlExtraNames / :EXTRA_NAMES')

# ============ 5. удалить вызов замены :EXTRA_NAMES ============
lines = [l for l in lines if 'String.Replace(sql, ":EXTRA_NAMES"' not in l]
log.append('удалена подстановка :EXTRA_NAMES')

# ============ 6. удалить extraPeriods ============
for k in range(len(lines) - 1, -1, -1):
    l = lines[k]
    if re.search(r'\bextraPeriods\b', l):
        del lines[k]
        log.append('удалена extraPeriods (строка %d)' % (k + 1))

# ============ 7. удалить _codeIds ============
for k in range(len(lines) - 1, -1, -1):
    if re.search(r'\b_codeIds\b', lines[k]):
        del lines[k]
        log.append('удалён _codeIds (строка %d)' % (k + 1))

# ============ 8. удалить мёртвые объявления _sqlNames/_analyticNames/_sqlExtraCaptions/_sqlExtraNames ============
for k in range(len(lines) - 1, -1, -1):
    if re.match(r'^\s*(_sqlNames|_analyticNames|_sqlExtraCaptions|_sqlExtraNames|_codeIds|extraPeriods)\s*:\s*\w+;\s*$', lines[k]):
        del lines[k]
        log.append('удалено объявление: ' + lines[k].strip() if k < len(lines) else '')

# ============ 9. удалить p_* (мёртвые модульные переменные) ============
removed_p = 0
for k in range(len(lines) - 1, -1, -1):
    if re.match(r'^\s*p_\w+\s*:\s*Variant;\s*$', lines[k]):
        del lines[k]
        removed_p += 1
if removed_p:
    log.append('удалено мёртвых p_* переменных: %d' % removed_p)

# ============ 10. удалить C_LINK_PARAMS ============
for k in range(len(lines) - 1, -1, -1):
    if re.match(r'^\s*Const C_LINK_PARAMS = ', lines[k]):
        del lines[k]
        log.append('удалена Const C_LINK_PARAMS')

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
