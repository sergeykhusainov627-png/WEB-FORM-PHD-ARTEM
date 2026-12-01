import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

# ---------- собрать карту: paramId -> (combo, attrId) ----------
mapping = {}   # paramId -> (comboExpr, attrId или "")
for i, l in enumerate(lines):
    m = re.match(r'^\s*Sub (D_\w+OnSelectionChange);', l)
    if not m:
        continue
    j = i
    while j < len(lines) and not re.match(r'^\s*End Sub ' + m.group(1), lines[j]):
        j += 1
    body = '\n'.join(lines[i:j + 1])
    m1 = re.search(r'selChanged\("(\w+)",\s*(D_\w+),\s*"(\w+)"\)', body)
    m2 = re.search(r'UpdateOpenDefHlinkFromSelection\("(\w+)",\s*(D_\w+)\.Selection,\s*"(\w+)"\)', body)
    m3 = re.search(r'SetParamSafe\("?(\w+)"?,\s*p_\w+\)', body)
    m4 = re.search(r'p_\w+ := (D_\w+)\.Selection\.ToVariant', body)
    if m1:
        mapping[m1.group(1)] = (m1.group(2), m1.group(3))
    elif m2:
        mapping[m2.group(1)] = (m2.group(2), m2.group(3))
    elif m3 and m4:
        mapping[m3.group(1)] = (m4.group(1), "")
    elif m3:
        # SetParamSafe(C_PARAM_X, p_x) — попробуем найти combo по имени p_
        name = m3.group(1)
        mapping[name] = ("", "")

print('карта параметров:', len(mapping))
for k in sorted(mapping):
    print('  %-12s -> %-16s attr=%r' % (k, mapping[k][0], mapping[k][1]))

# сохраняем карту для следующего шага
io.open(r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\tools\_param_combo_map.txt',
        'w', encoding='utf-8').write('\n'.join('%s|%s|%s' % (k, v[0], v[1]) for k, v in sorted(mapping.items())))
