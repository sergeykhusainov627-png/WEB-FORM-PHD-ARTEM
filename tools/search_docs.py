from openpyxl import load_workbook
import os, re

files = [
    r'C:\Users\Manya\Downloads\Поля боковикаxlsx.xlsx',
    r'C:\Users\Manya\Downloads\Поля LEFT and MULT.xlsx',
    r'C:\Users\Manya\Downloads\ТТ_Анализ и выгрузка данных ТЭП (1).xlsx',
]
queries = ['ЭСО', 'Вид деятельности', 'Вид показателя', 'Форм', 'покуп']

for path in files:
    if not os.path.exists(path):
        print('НЕТ ФАЙЛА:', path)
        continue
    print('=' * 80)
    print('ФАЙЛ:', os.path.basename(path))
    wb = load_workbook(path, data_only=True, read_only=True)
    for ws in wb.worksheets:
        print('--- лист:', ws.title, '(', ws.max_row, 'x', ws.max_column, ') ---')
        for row in ws.iter_rows(values_only=True):
            cells = ['' if c is None else str(c).strip() for c in row]
            line = ' | '.join(cells)
            if any(q.lower() in line.lower() for q in queries):
                print('   ', line[:300])
    wb.close()
