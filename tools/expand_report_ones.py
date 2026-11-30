import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

out, n_if, n_try = [], 0, 0
for l in lines:
    # однострочный If ... Then ...; End If;
    m = re.match(r'^(\s*)If (.+?) Then (.+?); End If;\s*$', l)
    if m:
        ind, cond, act = m.group(1), m.group(2), m.group(3)
        out.append(ind + 'If ' + cond + ' Then')
        out.append(ind + '\t' + act + ';')
        out.append(ind + 'End If;')
        n_if += 1
        continue
    # однострочный Try ...; Except On E: ... Do ...; End Try;
    m2 = re.match(r'^(\s*)Try (.+?); Except On (\w+): Exception Do (.+?); End Try;\s*$', l)
    if m2:
        ind, act, ev, exc = m2.group(1), m2.group(2), m2.group(3), m2.group(4)
        out.append(ind + 'Try')
        out.append(ind + '\t' + act + ';')
        out.append(ind + 'Except On ' + ev + ': Exception Do')
        out.append(ind + '\t' + exc + ';')
        out.append(ind + 'End Try;')
        n_try += 1
        continue
    out.append(l)

t = '\n'.join(out)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('раскрыто однострочных If:', n_if, '; Try:', n_try)
print('строк:', len(out), '; SHA-256:', hashlib.sha256(b).hexdigest())
