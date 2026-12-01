from openpyxl import load_workbook

wb = load_workbook(r'C:\Users\Manya\Downloads\ТТ_Анализ и выгрузка данных ТЭП (1).xlsx', data_only=True, read_only=True)
print('ЛИСТЫ:', [ws.title for ws in wb.worksheets])
for idx, ws in enumerate(wb.worksheets):
    print('=' * 70)
    print('[%d] %s (%sx%s)' % (idx, ws.title, ws.max_row, ws.max_column))
    n = 0
    for row in ws.iter_rows(values_only=True):
        cells = ['' if c is None else str(c).strip() for c in row[:6]]
        line = ' | '.join(x for x in cells if x)
        if line:
            n += 1
            print('   ', line[:170])
            if n >= 25:
                break
wb.close()
