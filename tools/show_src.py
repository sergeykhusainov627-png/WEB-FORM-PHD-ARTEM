import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
lines = io.open(p, encoding='utf-8').read().replace('\r\n', '\n').split('\n')

# найти блок src в шаблоне
start = next(k for k, l in enumerate(lines) if 'src AS (' in l)
print('src AS ( строка', start + 1)
k = start + 1
# печатаем SELECT-часть src до FROM
while k < len(lines) and 'FROM t1913698' not in lines[k] and k < start + 80:
    print('%5d | %s' % (k + 1, lines[k].rstrip()[:150]))
    k += 1
print('%5d | %s' % (k + 1, lines[k].rstrip()[:150]))
print()
print('=== строки joins (примеры) ===')
j = k
while j < len(lines) and 'WHERE D.IS_TEMPORARY' not in lines[j] and j < k + 80:
    print('%5d | %s' % (j + 1, lines[j].rstrip()[:150]))
    j += 1
