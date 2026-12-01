import io, re, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
log = []

# ============ 1. Универсальная функция: параметр из отметки комбо ============
if 'Sub setParamFromCombo' not in t:
    func = '''
	/// <summary>
	/// 	Универсально: значение параметра берётся из отметки комбо по атрибуту справочника.
	/// 	Не зависит от привязки атрибута в обработчике OnSelectionChange.
	/// </summary>
	Sub setParamFromCombo(paramId: String; combo: IWebDimensionCombo; attrId: String);
	Var
		dim: IDimInstance;
		sel: IDimSelection;
		attrs: IDimAttributesInstance;
		attr: IDimAttributeInstance;
		vals: Array Of Variant;
		i, idx: Integer;
	Begin
		If IsNull(combo) Then
			Return;
		End If;
		sel := combo.Selection;
		If IsNull(sel) Then
			Return;
		End If;
		If sel.SelectedCount = 0 Then
			Hyperlink.SetParamValue(paramId, "");
			Return;
		End If;
		dim := combo.DimInstance;
		If IsNull(dim) Then
			Return;
		End If;
		attrs := dim.Attributes;
		attr := attrs.FindById(attrId);
		If IsNull(attr) Then
			Debug.WriteLine("[АнализТЭП/форма] " + paramId + ": атрибут " + attrId + " не найден");
			Return;
		End If;
		vals := New Variant[sel.SelectedCount];
		For i := 0 To sel.SelectedCount - 1 Do
			idx := sel.Element(i);
			vals[i] := attr.Value(idx);
		End For;
		Hyperlink.SetParamValue(paramId, vals);
	End Sub setParamFromCombo;

	/// <summary>Синхронизация всех фильтров из отметок комбо перед построением запроса</summary>
	Sub syncFilterParams;
	Begin
		Try
			setParamFromCombo("PLANT", D_PLANT, "CODE");
			setParamFromCombo("CALYEAR", D_CALYEAR, "NAME");
			setParamFromCombo("ZLIB_INDC", D_ZLIB_INDC, "CODE");
			setParamFromCombo("ZPHD_STAT", D_ZPHD_STAT, "ZPHD_STAT");
			setParamFromCombo("ZTYPEIND", D_ZTYPEIND, "ID");
			setParamFromCombo("VENDOR", D_VENDOR, "VENDOR");
			setParamFromCombo("SOLD_TO", D_SOLD_TO, "CODE");
			setParamFromCombo("ZHRGRPMO", D_ZHRGRPMO, "ZHRGRPMO");
			setParamFromCombo("PROFIT_CTR", D_PROFIT_CTR, "PROFIT_CTR");
			setParamFromCombo("COSTCENTER", D_COSTCENTER, "COSTCENTER");
			setParamFromCombo("ZORGUNIT", D_ZORGUNIT, "ZORGU");
			setParamFromCombo("ZPH_USR2", D_ZPH_USR2, "ZPH_USR2");
			setParamFromCombo("ACTTYPE", D_ACTTYPE, "ACTTYPE");
			setParamFromCombo("ZEQUI", D_ZEQUI, "ZEQUI");
			setParamFromCombo("ZCLSVOBOR", D_ZCLSVOBOR, "ZCLSVOBOR");
			setParamFromCombo("MATERIAL", D_MATERIAL, "MATERIAL");
			setParamFromCombo("ZFUNC_LOC", D_ZFUNC_LOC, "ZFUNC_LOC");
			setParamFromCombo("ZSIU_FLD", D_ZSIU_FLD, "ZSIU_FLD");
			setParamFromCombo("POSID", D_POSID, "POSID");
			setParamFromCombo("PERIOD_TYPE", D_PERIOD_TYPE, "ID");
			logRecord(C_LOG_OP_FORM, True, "", "", "фильтры синхронизированы из отметок комбо");
		Except On E: Exception Do
			Debug.WriteLine("[АнализТЭП/форма] syncFilterParams: " + E.Message);
		End Try;
	End Sub syncFilterParams;
'''
    m = re.search(r'\n\tSub applyAll;', t)
    t = t[:m.start()] + '\n' + func + t[m.start():]
    log.append('добавлены setParamFromCombo / syncFilterParams')

# ============ 2. applyAll: синхронизация перед сборкой ============
old = '''	Sub applyAll;
	Begin
		Try
			RefreshFieldList;
			SafeGenerate;'''
new = '''	Sub applyAll;
	Begin
		Try
			// параметры фильтров берём прямо из отметок комбо (не зависим от OnSelectionChange)
			syncFilterParams;
			RefreshFieldList;
			SafeGenerate;'''
if old in t:
    t = t.replace(old, new, 1)
    log.append('applyAll: syncFilterParams перед RefreshFieldList')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('правок:', len(log))
for x in log:
    print('  - ' + x)
print('строк:', t.count('\n') + 1, '; SHA-256:', hashlib.sha256(b).hexdigest())
