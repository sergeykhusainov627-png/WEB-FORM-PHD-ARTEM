import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

print('setParamOrRemove:', len(re.findall(r'\bsetParamOrRemove\b', t)))

lines = t.split('\n')
removed = []

def remove_proc(name):
    global lines
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    if i is None:
        return False
    j = i
    while j < len(lines) and not re.match(r'^\s*End\s+(Sub|Function)\s+' + name + r';', lines[j]):
        j += 1
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    del lines[s:j + 1]
    removed.append(name)
    return True

for name in ('madeLinkForMyselfTst', 'UpdateHyperlinkParams', 'getCollectionValues', 'getAttValueByKey',
             'addStatusFields', 'addDimIf', 'addSumIf', 'CbNovemberOnChange', 'CbThirdQuarterOnChange'):
    remove_proc(name)

t2 = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t2.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('удалены:', ', '.join(removed))
print('строк:', len(lines), '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t2, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('UpdateOpenDefHlinkFromSelection', 'setParamOrRemove', 'C_STATUS_FIELD_SUFFIX', 'myArray'):
    print('  %-32s %d' % (sym, len(re.findall(r'\b' + sym + r'\b', t2))))
