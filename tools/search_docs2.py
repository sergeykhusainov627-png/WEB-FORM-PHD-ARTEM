from openpyxl import load_workbook

# 1) Справочники (ТТ) — таблица «Подпись | Справочник»
wb = load_workbook(r'C:\Users\Manya\Downloads\ТТ_Анализ и выгрузка данных ТЭП (1).xlsx', data_only=True, read_only=True)
print('=== ЛИСТ «Справочники» (полностью) ===')
ws = wb['Справочники']
for row in ws.iter_rows(values_only=True):
    cells = ['' if c is None else str(c).strip() for c in row[:8]]
    line = ' | '.join(x for x in cells if x)
    if line:
        print('  ', line[:200])
print()
print('=== ЛИСТ «Поля боковика» (первые 90) ===')
ws2 = wb['Поля боковика']
n = 0
for row in ws2.iter_rows(values_only=True):
    vals = ['' if c is None else str(c).strip() for c in row[:4]]
    line = ' | '.join(x for x in vals if x)
    if line:
        n += 1
        print('%3d. %s' % (n, line[:160]))
        if n >= 90:
            break
print()
print('=== ЛИСТ «Поля MULT» (первые 90) ===')
ws3 = wb['Поля MULT']
n = 0
for row in ws3.iter_rows(values_only=True):
    vals = ['' if c is None else str(c).strip() for c in row[:4]]
    line = ' | '.join(x for x in vals if x)
    if line:
        n += 1
        print('%3d. %s' % (n, line[:160]))
        if n >= 90:
            break
wb.close()
