import io, hashlib

dst = r'C:\Users\Manya\Downloads\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV (2) fixed.txt'
t = io.open(dst, encoding='utf-8').read().replace('\r\n', '\n')

n = 0

old1 = 'res := res + quoteLiteral(toIsoDate(arr[i] As String));'
new1 = 'res := res + quoteLiteral(String.Replace(toIsoDate(arr[i] As String), "-", ""));'
if old1 in t:
    t = t.replace(old1, new1, 1); n += 1

old2 = '\t\tReturn quoteLiteral(toIsoDate(value As String));'
new2 = '\t\tReturn quoteLiteral(String.Replace(toIsoDate(value As String), "-", ""));'
if old2 in t:
    t = t.replace(old2, new2, 1); n += 1

old3 = '''		If cntHigh = 0 Then
			Return "        AND CAST(" + field + " AS text) IN (:" + paramId + ")" + C_CRLF;
		End If;
		Return "        AND (CAST(" + field + " AS text) BETWEEN :" + paramId + " AND :" + highId + ")" + C_CRLF;'''
new3 = '''		If cntHigh = 0 Then
			Return "        AND REPLACE(CAST(" + field + " AS text), '-', '') IN (:" + paramId + ")" + C_CRLF;
		End If;
		Return "        AND (REPLACE(CAST(" + field + " AS text), '-', '') BETWEEN :" + paramId + " AND :" + highId + ")" + C_CRLF;'''
if old3 in t:
    t = t.replace(old3, new3, 1); n += 1

io.open(dst, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(dst, 'rb').read()
print('замен:', n, '/ 3')
print('строк:', t.count('\n') + 1, '; байт:', len(b))
print('SHA-256:', hashlib.sha256(b).hexdigest())
