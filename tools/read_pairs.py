from openpyxl import load_workbook
import geo  # noqa

wb = load_workbook(r'C:\Users\Manya\Downloads\ТТ_Анализ и выгрузка данных ТЭП (2).xlsx', data_only=True, read_only=True)
print('=== ЛИСТ PAIRS ===')
ws = wb['PAIRS']
rows = list(ws.iter_rows(values_only=True))
print('строк:', len(rows))
for r in rows[:40]:
    cells = ['' if c is None else str(c).strip() for c in r]
    line = ' | '.join(cells)
    if line.strip():
        print('  ', line[:240])
wb.close()
