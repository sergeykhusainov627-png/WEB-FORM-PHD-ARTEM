from openpyxl import load_workbook

wb = load_workbook(r'C:\Users\Manya\Downloads\ТТ_Анализ и выгрузка данных ТЭП (1).xlsx', data_only=True, read_only=True)
queries = ['эсо', 'вид деятельности', 'вид показателя', 'форм', 'покуп']
for idx, ws in enumerate(wb.worksheets):
    rows = list(ws.iter_rows(values_only=True))
    hits = []
    for r_i, row in enumerate(rows):
        cells = ['' if c is None else str(c).strip() for c in row]
        line = ' | '.join(x for x in cells if x)
        if any(q in line.lower() for q in queries):
            hits.append((r_i + 1, line))
    if hits:
        print('=' * 70)
        print('[%d] %s' % (idx, ws.title))
        for n, line in hits:
            print('  стр.%-4d %s' % (n, line[:220]))
wb.close()
