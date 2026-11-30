import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

out, n = [], 0
for l in lines:
    m = re.match(r'^(\s*)Except On (\w+): Exception Do End Try;\s*$', l)
    if m:
        ind, ev = m.group(1), m.group(2)
        out.append(ind + 'Except On ' + ev + ': Exception Do')
        out.append(ind + '\tDebug.WriteLine("[АнализТЭП] " + errText(' + ev + '));')
        out.append(ind + 'End Try;')
        n += 1
        continue
    out.append(l)

t = '\n'.join(out)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('раскрыто «Except ... Do End Try;»:', n)
print('строк:', len(out), '; SHA-256:', hashlib.sha256(b).hexdigest())
