from openpyxl import load_workbook

out = []

def dump(path, sheet_hint=None):
    wb = load_workbook(path, data_only=True, read_only=True)
    for ws in wb.worksheets:
        if sheet_hint and sheet_hint.lower() not in ws.title.lower():
            continue
        out.append('=' * 70)
        out.append('ФАЙЛ: %s | ЛИСТ: %s' % (path.split('\\')[-1], ws.title))
        for row in ws.iter_rows(values_only=True):
            cells = ['' if c is None else str(c).strip() for c in row]
            line = ' | '.join(x for x in cells if x)
            if line:
                out.append('   ' + line[:200])
    wb.close()

# поля боковика — ищем GRP/INDC/VARIANT
wb = load_workbook(r'C:\Users\Manya\Downloads\Поля боковикаxlsx.xlsx', data_only=True, read_only=True)
for ws in wb.worksheets:
    out.append('=' * 70)
    out.append('ЛИСТ: %s' % ws.title)
    for row in ws.iter_rows(values_only=True):
        cells = ['' if c is None else str(c).strip() for c in row]
        line = ' | '.join(x for x in cells if x)
        low = line.lower()
        if any(q in low for q in ('grp', 'indc', 'variant', 'вид', 'показ')):
            out.append('   ' + line[:200])
wb.close()

wb = load_workbook(r'C:\Users\Manya\Downloads\Поля LEFT and MULT.xlsx', data_only=True, read_only=True)
for ws in wb.worksheets:
    out.append('=' * 70)
    out.append('ФАЙЛ LEFT/MULT | ЛИСТ: %s' % ws.title)
    for row in ws.iter_rows(values_only=True):
        cells = ['' if c is None else str(c).strip() for c in row]
        line = ' | '.join(x for x in cells if x)
        low = line.lower()
        if any(q in low for q in ('grp', 'indc', 'variant', 'вид', 'показ')):
            out.append('   ' + line[:200])
wb.close()

import io
io.open(r'tools\_vp.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('готово, строк:', len(out))
