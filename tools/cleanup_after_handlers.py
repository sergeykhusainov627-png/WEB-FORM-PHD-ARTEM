import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

def proc_range(name):
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*(Sub|Function)\s+' + name + r'\b', l)), None)
    if i is None:
        return None
    j = i
    while j < len(lines) and not re.match(r'^\s*End\s+(Sub|Function)\s+' + name + r';', lines[j]):
        j += 1
    s = i
    while s > 0 and re.match(r'^\s*///', lines[s - 1]):
        s -= 1
    return s, j

# 1) удалить ставшие ненужными процедуры
for name in ('selChanged', 'UpdateOpenDefHlinkFromSelection', 'fillFieldListByStatusFlag',
             'SetParamSafe', 'paramText'):
    rng = proc_range(name)
    if rng:
        s, e = rng
        del lines[s:e + 1]
        log.append('удалена ' + name)

# 2) удалить мёртвые p_* переменные
n = 0
for k in range(len(lines) - 1, -1, -1):
    if re.match(r'^\s*p_\w+\s*:\s*Variant;\s*$', lines[k]):
        del lines[k]
        n += 1
log.append('удалено p_*: %d' % n)

# 3) удалить неиспользуемые константы C_PARAM_* (кроме P_SQL / P_TECH)
t = '\n'.join(lines)
n = 0
for k in range(len(lines) - 1, -1, -1):
    m = re.match(r'^\s*Const\s+(C_PARAM_\w+)\s*=', lines[k])
    if m:
        name = m.group(1)
        cnt = len(re.findall(r'\b' + re.escape(name) + r'\b', t))
        if cnt <= 1:
            del lines[k]
            n += 1
log.append('удалено неиспользуемых C_PARAM_*: %d' % n)

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
print('процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
