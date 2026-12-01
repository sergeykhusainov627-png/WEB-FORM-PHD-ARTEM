import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')

removed = []
out = []
i = 0
while i < len(lines):
    m = re.match(r'^\s*Sub (\w+);\s*$', lines[i])
    if m:
        name = m.group(1)
        # пустой обработчик: Sub X; / Begin / End Sub X;
        if (i + 2 < len(lines)
                and lines[i + 1].strip() == 'Begin'
                and re.match(r'^\s*End Sub ' + re.escape(name) + r';\s*$', lines[i + 2])):
            removed.append((name, i + 1))
            i += 3
            continue
    out.append(lines[i])
    i += 1

t = '\n'.join(out)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('удалено пустых обработчиков:', len(removed))
for n, ln in removed:
    print('  - %-36s (стр.%d)' % (n, ln))
print('строк:', len(out), '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
