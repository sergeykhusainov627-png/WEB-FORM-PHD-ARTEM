import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
log = []

i = next(k for k, l in enumerate(lines) if re.match(r'^\s*Sub RefreshFieldList', l))
j = next(k for k in range(i, len(lines)) if re.match(r'^\s*End Sub RefreshFieldList', lines[k]))

# разобрать CollectIfChecked
collect = [(k, lines[k].strip()) for k in range(i, j + 1) if 'CollectIfChecked(' in lines[k]]
analytics, periods = [], []
for k, l in collect:
    m = re.search(r'CollectIfChecked\((\w+),\s*"(\w+)"\)', l)
    if not m:
        continue
    name = m.group(1)
    if name.startswith('CB_') and name in ('CB_JANUARY', 'CB_FEBRUARY', 'CB_MARCH', 'CB_APRIL', 'CB_MAY', 'CB_JUNE',
                                           'CB_JULY', 'CB_AUGUST', 'CB_SEPTEMBER', 'CB_OCTOBER', 'CB_DECEMBER',
                                           'CB_FIRST_QUARTER', 'CB_SECOND_QUARTER', 'CB_FOURTH_QUARTER',
                                           'CB_SIX_MONTH', 'CB_NINE_MONTH', 'CB_YEAR'):
        periods.append(l)
    else:
        analytics.append(l)
print('аналитики:', len(analytics), '; периоды:', len(periods))

# новый RefreshFieldList + два коллектора
new_main = '''	Sub RefreshFieldList;
	Begin
		If IsNull(fieldList) Then
			fieldList := New StringList.Create;
		End If;
		fieldList.Clear;
		addFieldsWithoutCheckBox;
		CollectAnalytics;
		CollectPeriods;
'''

new_collectors = '''
	/// <summary>Сбор отмеченных аналитик (боковик)</summary>
	Sub CollectAnalytics;
	Begin
''' + '\n'.join('\t\t' + a for a in analytics) + '''
	End Sub CollectAnalytics;

	/// <summary>Сбор отмеченных периодов</summary>
	Sub CollectPeriods;
	Begin
''' + '\n'.join('\t\t' + a for a in periods) + '''
	End Sub CollectPeriods;
'''

# собрать новое тело: main + остаток после блока CollectIfChecked
rest_start = None
for k in range(i, j + 1):
    if 'buildExtraFields;' in lines[k]:
        rest_start = k
        break
rest = lines[rest_start:j + 1]

# заменить процедуру
lines[i:j + 1] = (new_main.split('\n') + rest)
# вставить коллекторы перед RefreshFieldList
k_insert = i
lines[k_insert:k_insert] = new_collectors.split('\n')
log.append('RefreshFieldList: %d CollectIfChecked -> CollectAnalytics(%d) + CollectPeriods(%d)'
           % (len(collect), len(analytics), len(periods)))

t = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', len(lines), '; процедур:', len(re.findall(r'^\s*(?:Sub|Function)\s+\w+', t, re.M)))
print('SHA-256:', hashlib.sha256(b).hexdigest())
