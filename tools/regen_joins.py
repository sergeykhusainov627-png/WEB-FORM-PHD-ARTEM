import io, re, subprocess, hashlib

repo_dir = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem'
p = repo_dir + r'\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'

# старый файл из коммита b55adef — там ещё был полный блок соединений
old = subprocess.run(['git', '-C', repo_dir, 'show', 'b55adef:Fore/WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'],
                     capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
old = old.replace('\r\n', '\n')
ol = old.split('\n')

base = next(k for k, l in enumerate(ol) if 'JOIN TBL_FAP_MULT TBL' in l)
whr = next(k for k in range(base, len(ol)) if 'WHERE D.IS_TEMPORARY = 2' in ol[k])
block = ol[base:whr]

joins = []
cur = None
for l in block:
    if 'LEFT JOIN ' in l:
        if cur:
            joins.append(cur)
        cur = [l]
    elif cur is not None:
        cur.append(l)
if cur:
    joins.append(cur)
print('соединений в старом файле:', len(joins))

def alias_of(b):
    for l in b:
        m = re.search(r'\+ "\s+(\w+)" \+ C_CRLF', l)
        if m:
            return m.group(1)
    return None

def to_expr(b):
    parts = []
    for l in b:
        s = l.strip()
        if s.startswith('+ '):
            s = s[2:]
        parts.append(s)
    return ' + '.join(parts)

parsed = []
for b in joins:
    a = alias_of(b)
    if a:
        parsed.append((a, to_expr(b)))
print('разобрано с псевдонимами:', len(parsed))
print('примеры:', [a for a, _ in parsed][:5], '...', [a for a, _ in parsed][-4:])

# заменить функцию dictJoinText в текущем файле
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
m = re.search(r'\n\t/// <summary>Текст LEFT JOIN справочника[^\n]*\n\tFunction dictJoinText[\s\S]*?\n\tEnd Function dictJoinText;', t)
if not m:
    m = re.search(r'\n\tFunction dictJoinText[\s\S]*?\n\tEnd Function dictJoinText;', t)
cases = []
for a, e in parsed:
    cases.append('\t\tIf alias = "%s" Then\n\t\t\tReturn %s;\n\t\tEnd If;' % (a, e))
new_func = '''
	/// <summary>Текст LEFT JOIN справочника по псевдониму (только нужные соединения)</summary>
	Function dictJoinText(alias: String): String;
	Begin
''' + '\n'.join(cases) + '''
		Return "";
	End Function dictJoinText;'''
if m:
    t = t[:m.start()] + new_func + t[m.end():]
    print('dictJoinText пересобран: %d соединений' % len(parsed))

# убрать неиспользуемую pos2
t = t.replace('\n\t\tpos2: Integer;', '')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
