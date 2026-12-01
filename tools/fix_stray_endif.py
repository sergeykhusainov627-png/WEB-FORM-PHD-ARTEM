import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

# удалить два осиротевших End If (из удалённых блоков extraPeriods и _sqlExtraNames)
removed = []
for k in range(len(lines) - 1, -1, -1):
    if lines[k].strip() == 'End If;':
        prev = lines[k - 1].strip() if k > 0 else ''
        # осиротевший: предыдущая строка — тоже End If; или пустая/присваивание без If
        if prev == 'End If;' or prev == '':
            del lines[k]
            removed.append(k + 1)

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('удалены осиротевшие End If:', removed)
print('строк:', len(lines), '; SHA-256:', hashlib.sha256(b).hexdigest())
