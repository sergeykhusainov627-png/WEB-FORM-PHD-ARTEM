import io, re, hashlib

src = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\tools\_patched_from_stand.fore'
dst = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\report\MOD_MAIN_ANALYSIS_TEP.fore'

t = io.open(src, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# 1) восстановить корректный If ... Else ... End If (после прошлых «раскрытий»)
bad = '''		If success Then
			vals[3] := 1; Else vals[3] := 0;
		End If;'''
good = '''		If success Then
			vals[3] := 1;
		Else
			vals[3] := 0;
		End If;'''
if bad in t:
    t = t.replace(bad, good, 1)
    log.append('исправлен If success/Else')

# 2) однострочные If ... Then ...; End If; -> многострочные
lines = t.split('\n')
out, n_if = [], 0
for l in lines:
    m = re.match(r'^(\s*)If (.+?) Then (.+?); End If;\s*$', l)
    if m and ' Else ' not in m.group(0):
        ind, cond, act = m.group(1), m.group(2), m.group(3)
        out.append(ind + 'If ' + cond + ' Then')
        out.append(ind + '\t' + act + ';')
        out.append(ind + 'End If;')
        n_if += 1
    else:
        out.append(l)
t = '\n'.join(out)
if n_if:
    log.append('раскрыто однострочных If: %d' % n_if)

# 3) Try X; Except On E: ... Do End Try; -> многострочные
lines = t.split('\n')
out, n_tr = [], 0
for l in lines:
    m = re.match(r'^(\s*)Try (.+?); Except On (\w+): Exception Do End Try;\s*$', l)
    if m:
        ind, act, ev = m.group(1), m.group(2), m.group(3)
        out += [ind + 'Try', ind + '\t' + act + ';', ind + 'Except On ' + ev + ': Exception Do',
                ind + '\tDebug.WriteLine("[АнализТЭП] закрытие: " + errText(' + ev + '));', ind + 'End Try;']
        n_tr += 1
    else:
        out.append(l)
t = '\n'.join(out)
if n_tr:
    log.append('раскрыто однострочных Try: %d' % n_tr)

# 4) Except On X: Exception Do End Try; -> многострочные
lines = t.split('\n')
out, n_ex = [], 0
for l in lines:
    m = re.match(r'^(\s*)Except On (\w+): Exception Do End Try;\s*$', l)
    if m:
        ind, ev = m.group(1), m.group(2)
        out += [ind + 'Except On ' + ev + ': Exception Do',
                ind + '\tDebug.WriteLine("[АнализТЭП] " + errText(' + ev + '));', ind + 'End Try;']
        n_ex += 1
    else:
        out.append(l)
t = '\n'.join(out)
if n_ex:
    log.append('раскрыто «Except ... Do End Try;»: %d' % n_ex)

# 5) косметика: выровнять отступы в блоках, вставленных с двойным табом
t = re.sub(r'\n\t\t(pos := sql\.IndexOf)', r'\n\t\t\1', t)

io.open(dst, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(dst, 'rb').read()
print('итог: строк %d, байт %d, SHA-256 %s' % (t.count('\n') + 1, len(b), hashlib.sha256(b).hexdigest()))
for x in log:
    print('  - ' + x)
