import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

def find_proc(name):
    """Возвращает (start, end) — диапазон процедуры с предшествующими ///-комментариями."""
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
    # поднимаемся по ///-комментариям
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    return s, j

# ============ 1. applyAll: убрать syncFilterParams ============
i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Sub applyAll', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Sub applyAll', lines[k]))
removed = []
for k in range(i, j + 1):
    s = lines[k].strip()
    if s in ('syncFilterParams;', '// параметры фильтров берём прямо из отметок комбо (не зависим от OnSelectionChange)'):
        removed.append(k)
for k in reversed(removed):
    del lines[k]
if removed:
    log.append('applyAll: убран вызов syncFilterParams')

# ============ 2-3. удалить syncFilterParams и setParamFromCombo ============
for name in ('syncFilterParams', 'setParamFromCombo'):
    rng = find_proc(name)
    if rng:
        s, e = rng
        del lines[s:e + 1]
        log.append('удалена %s (строки %d..%d)' % (name, s + 1, e + 1))

# ============ 4. D_MATERIALOnSelectionChange -> простой ============
rng = find_proc('D_MATERIALOnSelectionChange')
if rng:
    s, e = rng
    simple = [
        '\tSub D_MATERIALOnSelectionChange;',
        '\tBegin',
        '\t\tUpdateOpenDefHlinkFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");',
        '\t\tHyperlink.SetParamValueFromSelection("MATERIAL", D_MATERIAL.Selection, "MATERIAL");',
        '\tEnd Sub D_MATERIALOnSelectionChange;',
    ]
    lines[s:e + 1] = simple
    log.append('D_MATERIALOnSelectionChange: упрощён')

# ============ 5. showFound: убрать отладочный префикс ============
for k, l in enumerate(lines):
    if 'selectionsDebugText' in l:
        lines[k] = l.replace('TextArea1.Text := selectionsDebugText + text + C_CRLF + Hyperlink.Action;',
                             'TextArea1.Text := text + C_CRLF + Hyperlink.Action;')
        log.append('showFound: убран отладочный префикс')
        break
lines = [l for l in lines if '// отладка: отметки фильтров — в начале текста (потом уберём)' not in l]

# ============ 6. удалить selectionDebugText / selectionsDebugText ============
for name in ('selectionDebugText', 'selectionsDebugText'):
    rng = find_proc(name)
    if rng:
        s, e = rng
        del lines[s:e + 1]
        log.append('удалена %s' % name)

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
print()
print('контроль: syncFilterParams =', t.count('syncFilterParams'),
      '; setParamFromCombo =', t.count('setParamFromCombo'),
      '; DebugText =', t.count('DebugText'))
