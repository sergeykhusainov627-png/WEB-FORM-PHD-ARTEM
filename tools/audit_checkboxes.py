import io, re
from openpyxl import load_workbook

FP = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(FP, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.split('\n')

declared = sorted(set(re.findall(r'^\s*((?:CB_|Cb|B_)\w+):\s*WebCheckBox;', t, re.M)), key=str.upper)

# fieldMapDefs
i = t.find('Function fieldMapDefs'); j = t.find('End Function fieldMapDefs', i)
fmap = {}
for x in ''.join(re.findall(r'"([^"]*)"', t[i:j])).split(';'):
    if '=' in x:
        k, v = x.split('=', 1)
        fmap[k.strip()] = v.strip()

# аналитики
fill = set(re.findall(r'addDimPair\(cols, groups, tech, (CB_\w+),', t))
# динамические колонки периодов / сумм
extra = set(re.findall(r'addPeriodIfChecked\((CB_\w+),', t))
extra |= set(re.findall(r'addYtdPeriodIfChecked\((CB_\w+),', t))
extra |= set(re.findall(r'addCorrPeriodIfChecked\((CB_\w+),', t))
extra |= set(re.findall(r'addYtdPeriodIfChecked\((B_\w+),', t))
extra |= set(re.findall(r'addCorrPeriodIfChecked\((B_\w+),', t))
# справочные колонки (в блоках refCols используется шаблон (Not IsNull(CB_X)) And CB_X.Checked)
i_ref = t.find('// Справочные колонки')
j_ref = t.find('_sqlTech := _analyticTech;', i_ref)
refblock = t[i_ref:j_ref] if (i_ref > 0 and j_ref > i_ref) else ''
refs = set(re.findall(r'\b(CB_\w+)\b', refblock))

m = re.search(r'Const C_EXCLUDE_ANALYTICS\s*=\s*"([^"]*)"', t)
excl = set(x.strip().lower() for x in (m.group(1) if m else '').split(',') if x.strip())

def sheet_fields(path, idx):
    wb = load_workbook(path, data_only=True, read_only=True)
    ws = wb.worksheets[idx]
    vals = [str(r[0]).strip().lower() for r in ws.iter_rows(values_only=True) if r and r[0] is not None and str(r[0]).strip()]
    wb.close()
    return set(vals[1:])

left = sheet_fields(r'C:\Users\Manya\Downloads\Поля LEFT and MULT.xlsx', 0)
mult = sheet_fields(r'C:\Users\Manya\Downloads\Поля LEFT and MULT.xlsx', 1)
sources = left | mult
special_fields = {'zsiu_indv', 'zvalue_sng', 'period', 'zphd_stat', 'actvts', 'id1', 'zf_numb', 'owner', 'zph_acttype2', 'zph_higher'}

SERVICE = {'CB_DISPLAY_CODE_ANALYT', 'CB_ANALYTIC_SET', 'CB_MVP_TEP'}
out_ok, out_ref, out_extra, out_no_map, out_no_field, out_service, out_excl = [], [], [], [], [], [], []

for cb in declared:
    fld = fmap.get(cb, '')
    lf = fld.lower()
    in_fill, in_extra, in_ref = cb in fill, cb in extra, cb in refs
    if cb in SERVICE:
        out_service.append((cb, fld or '—', 'служебный'))
    elif in_ref:
        out_ref.append((cb, fld, 'справочная колонка'))
    elif in_extra:
        out_extra.append((cb, fld or '—', 'динамическая колонка'))
    elif not fld:
        out_no_map.append((cb, '—', 'нет в fieldMapDefs'))
    elif in_fill:
        if lf in excl:
            out_excl.append((cb, fld, 'в C_EXCLUDE_ANALYTICS'))
        elif lf in sources or lf in special_fields or lf.startswith('zsiu_indv'):
            out_ok.append((cb, fld, 'аналитика'))
        else:
            out_no_field.append((cb, fld, 'поля нет в источниках'))
    else:
        out_no_map.append((cb, fld, 'поле есть, контрол не подключён к сборке'))

out = []
out.append('АУДИТ ЧЕК-БОКСОВ: всего %d' % len(declared))
out.append('  аналитики (fillColumns): %d' % len(out_ok))
out.append('  справочные колонки (refCols): %d' % len(out_ref))
out.append('  динамические колонки периодов/сумм: %d' % len(out_extra))
out.append('  служебные: %d' % len(out_service))
out.append('  НЕ ВЫВОДЯТСЯ: %d  (нет карты %d, поле не подключено %d, исключено %d, нет поля %d)' % (
    len(out_no_map) + len(out_no_field) + len(out_excl) + 0, len([x for x in out_no_map if x[1] == '—']),
    len([x for x in out_no_map if x[1] != '—']), len(out_excl), len(out_no_field)))
out.append('')

def dump(title, rows):
    out.append('=== %s (%d) ===' % (title, len(rows)))
    for cb, fld, why in rows:
        out.append('  %-30s %-16s %s' % (cb, fld, why))
    out.append('')

dump('1. НЕ ВЫВОДЯТСЯ: поле есть в карте, но контрол не подключён', [x for x in out_no_map if x[1] != '—'])
dump('2. НЕ ВЫВОДЯТСЯ: нет записи в fieldMapDefs', [x for x in out_no_map if x[1] == '—'])
dump('3. НЕ ВЫВОДЯТСЯ: поля нет в источниках', out_no_field)
dump('4. НЕ ВЫВОДЯТСЯ: исключено из аналитик', out_excl)
dump('5. Справочные колонки', out_ref)
dump('6. Служебные', out_service)
dump('7. Динамические (периоды/суммы)', out_extra)

io.open(r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\tools\_audit.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('готово: ok=%d ref=%d extra=%d no_map=%d no_field=%d excl=%d service=%d' % (
    len(out_ok), len(out_ref), len(out_extra), len(out_no_map), len(out_no_field), len(out_excl), len(out_service)))
