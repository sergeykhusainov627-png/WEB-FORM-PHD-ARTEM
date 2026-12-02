import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. вернуть вызов bindFilterCombos в initialization ============
if 'bindFilterCombos;' not in t:
    t = t.replace('\t\tInitOutputFieldIds;\n\tEnd Sub initialization;',
                  '\t\tInitOutputFieldIds;\n\t\tbindFilterCombos;\n\tEnd Sub initialization;', 1)
    log.append('initialization: восстановлен вызов bindFilterCombos')

# ============ 2. перенести блок CB_IND_TYPE из formsCte-секции в refCols ============
block_pat = re.compile(
    r'\n\t\tIf \(Not IsNull\(CB_IND_TYPE\)\) And CB_IND_TYPE\.Checked Then\n'
    r'\t\t\t// вид показателя: все группы показателя, агрегированные через запятую\n'
    r'[\s\S]*?\n\t\tEnd If;')
bm = block_pat.search(t)
if bm:
    block = bm.group(0)
    t = t[:bm.start()] + t[bm.end():]
    # вставить после refsTech := ""; в секции справочных колонок
    anchor = '\t\t// Справочные колонки — по чек-боксам «Вид деятельности», «Вид показателя», «Формы ТЭП СНГ»\n\t\trefCols := "";\n\t\trefsTech := "";\n'
    if anchor in t:
        t = t.replace(anchor, anchor + block + '\n', 1)
        log.append('блок CB_IND_TYPE перенесён в секцию refCols (был до refCols := "", из-за чего стирался)')
    else:
        log.append('ВНИМАНИЕ: anchor refCols не найден')

# ============ 3. в formsCte-секции оставить только formsCte (проверить, что блок на месте) ============
if 'formsCte := "Forms_Agg AS (' not in t:
    log.append('ВНИМАНИЕ: formsCte потерян')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
print()
lines = t.split('\n')
for k, l in enumerate(lines, 1):
    if 'CB_IND_TYPE' in l or 'bindFilterCombos' in l or 'refsTech := ""' in l or 'formsCte := "Forms_Agg' in l:
        print('%5d | %s' % (k, l.strip()[:150]))
