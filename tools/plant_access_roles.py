import io, hashlib

p = r'C:\Users\Manya\Documents\deepseek-harness\default-workspace\web-form-phd-artem\Fore\WFRM_PHD_ANALISIS_TEP_COPY_FOR_DEV.fore'
t = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')

old_const = '''	Const C_ACCESS_SP_GROUP = "PHD_ADMIN";
	Const C_ACCESS_SP_GROUP_PREFIX = "PHD_CURATOR_";'''
new_const = '''	// Группы, у которых выбор СП (D_PLANT) не ограничен: могут выбрать любое СП
	Const C_ACCESS_SP_FREE_GROUPS = "PHD_CURATOR_AU,PHD_CURATOR_PEU,PHD_CURATOR_PAO,PHD_RESET_STATUS,PHD_ADMIN,PHD_ADMIN_ALL";
	// Группы, которым СП подставляется по умолчанию без права выбора (остальные роли — как раньше)
	Const C_ACCESS_SP_LOCKED_GROUPS = "PHD_DATA_PREPARE,PHD_DATA_PREPARE_KR,PHD_DATA_PREPARE_TABLE1,PHD_DATA_PREPARE_COST,PHD_DATA_SENDING,PHD_DATA_SENDING_TABLE1,PHD_DATA_SENDING_COST,PHD_DATA_CONFIRM";'''
if old_const not in t:
    raise SystemExit('Константы C_ACCESS_SP_* не найдены')
t = t.replace(old_const, new_const, 1)

old_ignore = '''	// ВРЕМЕННО: True — не ограничивать выбор СП по BUS_AREA пользователя (для отладки)
	Const C_IGNORE_PLANT_RIGHTS = True;'''
new_ignore = '''	// Ограничение выбора СП включено (True — отключить ограничение для отладки)
	Const C_IGNORE_PLANT_RIGHTS = False;'''
if old_ignore in t:
    t = t.replace(old_ignore, new_ignore, 1)

old_funcs = '''	/// <summary>
	/// 	Ограничение на вывод (выбор) СП: PHD_ADMIN и PHD_CURATOR_* выбирают любое СП,
	/// 	остальным подставляется СП из основной записи пользователя и выбор запрещается.
	/// </summary>
	Sub applyPlantAccessRights;
	Var
		spCode: String;
	Begin
		If C_IGNORE_PLANT_RIGHTS Then
			Return;
		End If;
		If IsNull(D_PLANT) Then
			Return;
		End If;
		If isPlantPrivileged Then
			Return;
		End If;
		
		spCode := getUserSP;
		If spCode.IsEmpty Then
			// Полномочий нет и СП не определён — оставляем выбор, иначе форму нельзя заполнить
			Return;
		End If;
		
		setComboSelectionByAttribute(D_PLANT, C_PARAM_PLANT, "CODE", spCode);
		D_PLANT.Enabled := False;
	End Sub applyPlantAccessRights;
	
	Function isPlantPrivileged: Boolean;
	Var
		user: IMetabaseUser;
		group: ISecuritySubject;
	Begin
		user := MB.LogonSession.User;
		If IsNull(user) Then
			Return False;
		End If;
		If user.IsAdmin Then
			Return True;
		End If;
		
		For Each group In user.MemberOf Do
			If Not IsNull(group) Then
				If group.Name = C_ACCESS_SP_GROUP Then
					Return True;
				End If;
				If group.Name.StartsWith(C_ACCESS_SP_GROUP_PREFIX) Then
					Return True;
				End If;
			End If;
		End For;
		
		Return False;
	End Function isPlantPrivileged;'''

new_funcs = '''	/// <summary>
	/// 	Ограничение выбора СП (D_PLANT):
	/// 	роли из C_ACCESS_SP_FREE_GROUPS (и администраторы) выбирают любое СП;
	/// 	остальным (в т.ч. C_ACCESS_SP_LOCKED_GROUPS) подставляется СП из основной записи
	/// 	пользователя и выбор запрещается (Enabled := False).
	/// </summary>
	Sub applyPlantAccessRights;
	Var
		spCode: String;
	Begin
		If C_IGNORE_PLANT_RIGHTS Then
			Return;
		End If;
		If IsNull(D_PLANT) Then
			Return;
		End If;
		If isPlantPrivileged Then
			D_PLANT.Enabled := True;
			Return;
		End If;
		
		spCode := getUserSP;
		If spCode.IsEmpty Then
			// Полномочий нет и СП не определён — оставляем выбор, иначе форму нельзя заполнить
			Return;
		End If;
		
		setComboSelectionByAttribute(D_PLANT, C_PARAM_PLANT, "CODE", spCode);
		D_PLANT.Enabled := False;
	End Sub applyPlantAccessRights;
	
	/// <summary>Есть ли у пользователя право выбора любого СП: администратор или группа из C_ACCESS_SP_FREE_GROUPS</summary>
	Function isPlantPrivileged: Boolean;
	Var
		user: IMetabaseUser;
		group: ISecuritySubject;
	Begin
		user := MB.LogonSession.User;
		If IsNull(user) Then
			Return False;
		End If;
		If user.IsAdmin Then
			Return True;
		End If;
		
		For Each group In user.MemberOf Do
			If Not IsNull(group) Then
				If String.Contains("," + C_ACCESS_SP_FREE_GROUPS + ",", "," + group.Name + ",") Then
					Return True;
				End If;
			End If;
		End For;
		
		Return False;
	End Function isPlantPrivileged;'''

if old_funcs not in t:
    raise SystemExit('Функции applyPlantAccessRights/isPlantPrivileged не найдены (или уже изменены)')
t = t.replace(old_funcs, new_funcs, 1)

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n'))
b = io.open(p, 'rb').read()
print('готово; строк:', t.count('\n') + 1, '; байт:', len(b))
print('SHA-256:', hashlib.sha256(b).hexdigest())
