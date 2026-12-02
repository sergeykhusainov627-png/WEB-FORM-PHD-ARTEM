import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. CB_AREA -> ADM_AREA (поле adm_area есть в боковике) ============
if 'CB_AREA=ADM_AREA' not in t:
    # найдём место в fieldMapDefs и вставим пару
    m = re.search(r'"(CB_PLANT=PLANT;)', t)
    if m:
        t = t[:m.start(1)] + 'CB_AREA=ADM_AREA;' + t[m.start(1):]
        log.append('fieldMapDefs: + CB_AREA=ADM_AREA')

# ============ 2. убрать из fieldMapDefs мёртвые пары (полей нет в t1913698 / TBL_FAP_MULT) ============
dead = ['CB_VOLUME=ZPH_VOLUME', 'CB_TRUD=ZPH_TRUD', 'CB_FUNCTION_OF_WOKERS=ZPH_FUNC',
        'CB_COMPARABLE_PRICES=ZPH_PRICE_CP', 'CB_CURRENT_PRICES=ZPH_PRICE_CD',
        'CB_ACTTYPE2=ZPH_ACTTYPE2', 'CbHigherInd=ZPH_HIGHER']
for pair in dead:
    if pair + ';' in t:
        t = t.replace(pair + ';', '', 1)
        log.append('fieldMapDefs: убрана мёртвая пара ' + pair)

# ============ 3. CB_AREA добавить в fillColumns (analytic) ============
if 'addDimPair(cols, groups, tech, CB_AREA,' not in t:
    m2 = re.search(r'\n\t\taddDimPair\(cols, groups, tech, CB_ACTTYPE, "CB_ACTTYPE"\);', t)
    if m2:
        t = t[:m2.end()] + '\n\t\taddDimPair(cols, groups, tech, CB_AREA, "CB_AREA");' + t[m2.end():]
        log.append('fillColumns: + CB_AREA')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
