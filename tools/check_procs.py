import io, re

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

# объявленные процедуры/функции
declared = set()
for m in re.finditer(r'^\s*(?:Sub|Function)\s+(\w+)', t, re.M):
    declared.add(m.group(1))

# вызовы вида Name(...) без точки перед именем
calls = set()
for m in re.finditer(r'(?<![\.\w])([A-Za-z_]\w*)\s*\(', t):
    calls.add(m.group(1))

# известные встроенные/ключевые слова, которые не являются нашими процедурами
builtins = {
    'If', 'For', 'While', 'Repeat', 'Try', 'Except', 'Function', 'Sub', 'Procedure', 'End', 'Begin',
    'Var', 'Const', 'Return', 'New', 'And', 'Or', 'Not', 'Is', 'In', 'To', 'Do', 'Then', 'Else',
    'ElseIf', 'Continue', 'Break', 'Raise', 'Debug', 'String', 'Array', 'Variant', 'Integer',
    'Boolean', 'Double', 'Decimal', 'Object', 'Exception', 'DateTime', 'Math', 'Char', 'Int64',
    'Hashtable', 'StringList', 'Stringlist', 'New', 'For', 'Each', 'As', 'Case', 'Select',
    'Public', 'Private', 'Protected', 'Static', 'Class', 'Property', 'Get', 'Set', 'Var',
    'Paramarray', 'ByVal', 'ByRef', 'Of', 'Module', 'Imports', 'Namespace', 'Event', 'WithEvents',
    'Me', 'Self', 'True', 'False', 'Null', 'Nothing', 'Continue', 'Exit',
}

missing = sorted(calls - declared - {b for b in builtins})

out = []
out.append('=== не объявленные, но вызываемые идентификаторы (кандидаты в ошибки) ===')
for name in missing:
    # позиция первого использования
    idx = None
    for m in re.finditer(r'(?<![\.\w])' + re.escape(name) + r'\s*\(', t):
        line = t[:m.start()].count('\n') + 1
        idx = line
        break
    out.append('  %-34s (первое использование: стр.%s)' % (name, idx))
out.append('')
out.append('=== проверка конкретных: объявлена ли процедура ===')
for name in ('applyReplacements', 'ensureList', 'literalsFromValue', 'selectionValues', 'paramValues',
             'comboByParam', 'paramAttr', 'nameColumnExpr', 'dictJoinText', 'groupFilterSql',
             'dictFilterSql', 'formFilterSql', 'countRows', 'getDatabase', 'showFound', 'bindFilterCombos',
             'fieldMapDefs', 'filtersDefs', 'paramAttrDefs', 'nameExprsMap', 'joinTextsMap', 'comboMap',
             'isSrcBaseField', 'addDim', 'addDimPair', 'addColumnsForSet', 'addExtraColumn',
             'addExtraForType', 'addExtraForTypes', 'getSelectedTypeIds', 'addPeriodIfChecked',
             'addYtdPeriodIfChecked', 'addCorrPeriodIfChecked', 'addCodeFields', 'CollectAnalytics',
             'CollectIfChecked', 'addFieldToList', 'addFieldsWithoutCheckBox', 'buildExtraFields',
             'RefreshFieldList', 'SafeGenerate', 'applyAll', 'ButtonApplyOnClick', 'logRecord',
             'logLong', 'logCut', 'logErrText', 'logUser', 'showError', 'errText', 'setField',
             'setParamOrRemove', 'initOutputDefaults', 'SetCheckBoxIfExists', 'setComboSelectionByAttribute',
             'applyPlantAccessRights', 'isPlantPrivileged', 'listTextSep', 'quoteLiteral',
             'paramLiterals', 'literalsText', 'nsiTable', 'setRegularPeriods', 'setYtdPeriods',
             'setCorrPeriods', 'buildFilterSql', 'buildSql', 'initialization', 'ANALIZ_TEP_FORM_ON_SHOW'):
    ok = name in declared
    out.append('  %-34s %s' % (name, 'OK' if ok else 'НЕ ОБЪЯВЛЕНА!'))

io.open(r'tools\_procs.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('готово, кандидатов:', len(missing))
