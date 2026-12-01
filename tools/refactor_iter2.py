import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ A. убрать CollectPeriods (no-op: поля ZSIU_INDV_* отсекаются) ============
if 'Sub CollectPeriods' in t:
    m = re.search(r'\n\t/// <summary>[^\n]*\n\tSub CollectPeriods;[\s\S]*?\n\tEnd Sub CollectPeriods;', t)
    if not m:
        m = re.search(r'\n\tSub CollectPeriods;[\s\S]*?\n\tEnd Sub CollectPeriods;', t)
    t = t[:m.start()] + t[m.end():]
    t = t.replace('\t\tCollectPeriods;\n', '')
    log.append('удалён CollectPeriods (его поля отсекаются addDimPair)')

# ============ B. убрать мёртвую плумбинг-«names/captions» ============
# addDim / addDimPair / fillColumns — убрать параметр names
t = t.replace('Sub addDim(cols, groups, tech, names: StringList; field, caption: String);',
              'Sub addDim(cols, groups, tech: StringList; field, caption: String);', 1)
t = t.replace('Sub addDimPair(cols, groups, tech, names: StringList; cb: IWebCheckBox; controlName: String);',
              'Sub addDimPair(cols, groups, tech: StringList; cb: IWebCheckBox; controlName: String);', 1)
t = t.replace('Sub fillColumns(cols, groups, tech, names: StringList);',
              'Sub fillColumns(cols, groups, tech: StringList);', 1)
t = t.replace('\t\tnames.Add(caption);\n', '')
t = t.replace('addDim(cols, groups, tech, names, field, caption);', 'addDim(cols, groups, tech, field, caption);', 1)
t = t.replace('addDim(cols, groups, tech, names, fld, caption);', 'addDim(cols, groups, tech, fld, caption);', 1)
t = t.replace('addDim(cols, groups, tech, names, fld + "_name", caption + " (наименование)");',
              'addDim(cols, groups, tech, fld + "_name", caption + " (наименование)");', 1)
# 76 вызовов addDimPair(cols, groups, tech, names, CB_X, "CB_X")
t = re.sub(r'\n(\t\taddDimPair\(cols, groups, tech, )names, ', r'\n\1', t)
# buildSql: убрать captions
t = t.replace('\t\tcols, groups, techs, captions: StringList;', '\t\tcols, groups, techs: StringList;', 1)
t = t.replace('\t\tcaptions := New StringList.Create;\n', '')
t = t.replace('fillColumns(cols, groups, techs, captions);', 'fillColumns(cols, groups, techs);', 1)
log.append('убран мёртвый плумбинг names/captions (addDim/addDimPair/fillColumns/buildSql)')

# ============ C. extraYtdPeriods (заполняется, не читается) ============
n = 0
for k in range(len(t.split('\n')) - 1, -1, -1):
    pass
lines = t.split('\n')
for k in range(len(lines) - 1, -1, -1):
    l = lines[k]
    if re.search(r'\bextraYtdPeriods\b', l):
        del lines[k]
        n += 1
t = '\n'.join(lines)
log.append('удалён extraYtdPeriods (%d строк)' % n)

# ============ D. кнопки: три хелпера + 6 однострочных обработчиков ============
periods = [('CB_JANUARY', 'CB_JANUARY'), ('CB_FEBRUARY', 'CB_FEBRUARY'), ('CB_MARCH', 'CB_MARCH'),
           ('CB_APRIL', 'CB_APRIL'), ('CB_MAY', 'CB_MAY'), ('CB_JUNE', 'CB_JUNE'), ('CB_JULY', 'CB_JULY'),
           ('CB_AUGUST', 'CB_AUGUST'), ('CB_SEPTEMBER', 'CB_SEPTEMBER'), ('CB_OCTOBER', 'CB_OCTOBER'),
           ('CB_NOVEMBER', 'CB_NOVEMBER'), ('CB_DECEMBER', 'CB_DECEMBER'),
           ('CB_FIRST_QUARTER', 'CB_FIRST_QUARTER'), ('CB_SECOND_QUARTER', 'CB_SECOND_QUARTER'),
           ('CB_SIX_MONTH', 'CB_SIX_MONTH'), ('CB_THIRD_QUARTER', 'CB_THIRD_QUARTER'),
           ('CB_NINE_MONTH', 'CB_NINE_MONTH'), ('CB_FOURTH_QUARTER', 'CB_FOURTH_QUARTER'),
           ('CB_YEAR', 'CB_YEAR')]

def helper(name, combos):
    body = '\n'.join('\t\tsetField(%s, value);' % c for c in combos)
    return '\tSub %s(value: Boolean);\n\tBegin\n%s\n\tEnd Sub %s;\n' % (name, body, name)

if 'Sub setRegularPeriods' not in t:
    regular = [c for c, _ in periods]
    ytd = [c + '_YEAR_TO_DATE' for c, _ in periods if c != 'CB_SIX_MONTH'] + ['B_SIX_MONTH_YEAR_TO_DATE']
    corr = [c + '_CORR' for c, _ in periods]
    helpers = (helper('setRegularPeriods', regular) + '\n'
               + helper('setYtdPeriods', ytd) + '\n'
               + helper('setCorrPeriods', corr) + '\n')
    # вставить перед первым BTN_KEYFIGURESOnClick
    anchor = next(k for k, l in enumerate(t.split('\n')) if re.match(r'^\s*Sub BTN_KEYFIGURESOnClick', l))
    lines = t.split('\n')
    lines[anchor:anchor] = helpers.split('\n')
    t = '\n'.join(lines)
    log.append('добавлены setRegularPeriods/setYtdPeriods/setCorrPeriods (%d/%d/%d)' % (len(regular), len(ytd), len(corr)))

# заменить тела 6 обработчиков
handlers = {
    'BTN_KEYFIGURESOnClick': 'setRegularPeriods(True);',
    'FIELDS_NONSOnClick': 'setRegularPeriods(False);',
    'BTN_KEYFIGURES2OnClick': 'setYtdPeriods(True);',
    'FIELDS_NONS2OnClick': 'setYtdPeriods(False);',
    'BTN_KEYFIGURES3OnClick': 'setCorrPeriods(True);',
    'BTN_FIELDS_NONS3OnClick': 'setCorrPeriods(False);',
}
lines = t.split('\n')
for name, call in handlers.items():
    i = next((k for k, l in enumerate(lines) if re.match(r'^\s*Sub ' + name + r';', l)), None)
    if i is None:
        continue
    j = i
    while j < len(lines) and not re.match(r'^\s*End Sub ' + name + r';', lines[j]):
        j += 1
    lines[i:j + 1] = ['\tSub ' + name + ';', '\tBegin', '\t\t' + call, '\tEnd Sub ' + name + ';']
t = '\n'.join(lines)
log.append('6 обработчиков кнопок -> однострочные (через хелперы)')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
print()
for sym in ('CollectPeriods', 'extraYtdPeriods', 'captions', 'names: StringList', 'FindByName', 'Self.Components'):
    print('  %-20s %d' % (sym, t.count(sym)))
