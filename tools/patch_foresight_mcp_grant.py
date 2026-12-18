import io

ROOT = r'E:\workspaces deepseek\MCP Форсайт соббственный проект\src\foresight_mcp'


def read(p):
    return io.open(p, encoding='utf-8').read()


def write(p, text):
    io.open(p, 'w', encoding='utf-8', newline='').write(text)


# ---------------- kernel.py: Repository.grant_rights ----------------
kp = ROOT + r'\desktop\kernel.py'
k = read(kp)
anchor = '    # ---------------------------------------------------------------- запись\n\n    def module_write('
if anchor not in k:
    raise SystemExit('kernel anchor not found')
if 'def grant_rights(' not in k:
    method = '''    # ---------------------------------------------------------------- права доступа

    def grant_rights(self, ident: str, subjects: list[str] | str | None = None,
                     rights: str = "Write", dry_run: bool = True) -> dict[str, Any]:
        """Выдать разрешающие права (ACE AccessAllowed) субъектам на объект репозитория.

        subjects — имена ролей/групп/пользователей (список или строка через запятую);
        rights — имена через запятую из MetabaseObjectPredefinedRights:
        All=1, Read=2, Write=4, Access=8, Delete=16 (Write — «изменение данных объекта»).
        Существующий разрешающий ACE дополняется маской, иначе создаётся новый;
        запреты (AccessDenied) не трогаются. dry_run=True — только показать изменения.
        """
        masks = {"all": 1, "read": 2, "write": 4, "access": 8, "delete": 16}
        ident = (ident or "").strip()
        if not ident:
            raise KernelError("Нужен идентификатор объекта")
        if isinstance(subjects, str):
            raw = subjects.replace("\\n", ",").replace(";", ",").split(",")
        else:
            raw = [str(part) for part in (subjects or [])]
        names = [part.strip() for part in raw if part and part.strip()]
        if not names:
            raise KernelError("Нужен список субъектов (роли/группы/пользователи)")
        mask = 0
        unknown: list[str] = []
        for part in str(rights or "Write").replace(";", ",").split(","):
            key = part.strip().lower()
            if not key:
                continue
            if key in masks:
                mask |= masks[key]
            else:
                unknown.append(part.strip())
        if unknown:
            raise KernelError("Неизвестные права: " + ", ".join(unknown)
                              + ". Доступно: All, Read, Write, Access, Delete")
        if not mask:
            raise KernelError("Не заданы права")
        if not dry_run:
            pass  # ограничение --allow-write проверяет BridgeState

        descriptor = self.item(ident)
        security = self.metabase.Security
        result: dict[str, Any] = {
            "id": ident, "rights": str(rights), "mask": mask, "dry_run": bool(dry_run),
            "subjects": [], "missing": [], "changed": [],
        }
        resolved = []
        for name in names:
            try:
                subject = security.ResolveName(name)
            except Exception:  # noqa: BLE001
                subject = None
            if subject is None:
                result["missing"].append(name)
            else:
                resolved.append((name, subject))
        if not resolved:
            result["available_groups"] = self._security_group_names(security)
            return result

        lic = None
        try:
            try:
                lic = self.metabase.RequestLicense(11)  # UiLicenseFeatureType.lftAdm
            except Exception:  # noqa: BLE001
                lic = None
            sec = descriptor.SecurityDescriptor
            sec.Edit()
            acl = sec.Acl
            entries = []
            for index in range(int(acl.Count or 0)):
                try:
                    entries.append(acl.Item(index))
                except Exception:  # noqa: BLE001
                    continue
            for name, subject in resolved:
                sid = str(subject.Sid.AsString)
                entry = None
                for candidate in entries:
                    try:
                        if int(candidate.Type) == 1 and str(candidate.Sid.AsString) == sid:
                            entry = candidate
                            break
                    except Exception:  # noqa: BLE001
                        continue
                record: dict[str, Any] = {"subject": name, "sid": sid}
                if entry is not None:
                    before = int(entry.AccessMask or 0)
                    after = before | mask
                    record["before"] = before
                    record["after"] = after
                    record["action"] = "update"
                    if (not dry_run) and after != before:
                        entry.AccessMask = after
                        result["changed"].append(name)
                else:
                    record["before"] = 0
                    record["after"] = mask
                    record["action"] = "add"
                    if not dry_run:
                        acl.AddAce(1, subject.Sid, mask)  # AceType.aceAccessAllowed
                        result["changed"].append(name)
                result["subjects"].append(record)
            if dry_run:
                try:
                    sec.Revert()
                except Exception:  # noqa: BLE001
                    pass
            else:
                sec.Apply(False)
        finally:
            lic = None
            import gc

            gc.collect()
        return result

    @staticmethod
    def _security_group_names(security: Any, limit: int = 30) -> list[str]:
        """Имена групп репозитория (подсказка, если субъект не найден)."""
        names: list[str] = []
        try:
            groups = security.AllGroups
            for index in range(int(groups.Count or 0)):
                try:
                    names.append(str(groups.Item(index).Name))
                except Exception:  # noqa: BLE001
                    continue
                if len(names) >= limit:
                    break
        except Exception:  # noqa: BLE001
            return names
        return names

'''
    k = k.replace(anchor, method + anchor, 1)
    write(kp, k)
    print('kernel.py: grant_rights added')
else:
    print('kernel.py: already has grant_rights')

# ---------------- bridge_server.py: BridgeState.grant_rights + dispatch ----------------
bp = ROOT + r'\desktop\bridge_server.py'
b = read(bp)
anchor2 = '    def module_create(self, id: str, name: str = "", text: str = "", parent_id: str = "") -> dict[str, Any]:'
if anchor2 not in b:
    raise SystemExit('bridge anchor not found')
if 'def grant_rights(' not in b:
    bridge_method = '''    def grant_rights(self, id: str, subjects: list | str | None = None, rights: str = "Write",
                     dry_run: bool = True) -> dict[str, Any]:
        """Выдать права на объект репозитория субъектам (роли/группы/пользователи)."""
        if not dry_run and not self.allow_write:
            raise KernelError("Изменение прав доступа запрещено: запустите мост с --allow-write (или FORE_ALLOW_WRITE=1)")
        result = self._repository().grant_rights(id, subjects, rights=rights, dry_run=dry_run)
        if result.get("changed"):
            self.metrics["writes"] += 1
            self._bump_epoch()
        return result

'''
    b = b.replace(anchor2, bridge_method + anchor2, 1)
    old_line = '            "module_create": self.module_create,\n'
    if old_line not in b:
        raise SystemExit('dispatch anchor not found')
    b = b.replace(old_line, '            "grant_rights": self.grant_rights,\n' + old_line, 1)
    write(bp, b)
    print('bridge_server.py: grant_rights added + dispatch')
else:
    print('bridge_server.py: already has grant_rights')

# ---------------- client.py ----------------
cp = ROOT + r'\desktop\client.py'
c = read(cp)
if 'def grant_rights(' not in c:
    anchor3 = '    def module_create(self, ident: str, name: str = "", text: str = "",\n'
    if anchor3 not in c:
        raise SystemExit('client anchor not found')
    cm = '''    def grant_rights(self, ident: str, subjects: list[str] | str | None = None,
                     rights: str = "Write", dry_run: bool = True) -> dict[str, Any]:
        return self.call("grant_rights", id=ident, subjects=subjects, rights=rights, dry_run=dry_run)

'''
    c = c.replace(anchor3, cm + anchor3, 1)
    write(cp, c)
    print('client.py: grant_rights added')
else:
    print('client.py: already has grant_rights')

# ---------------- server.py: MCP tool ----------------
sp = ROOT + r'\server.py'
s = read(sp)
if 'def grant_rights(' not in s:
    anchor4 = 'def main() -> None:\n'
    if anchor4 not in s:
        raise SystemExit('server anchor not found')
    tool = '''_GRANT_RIGHTS_DEFAULT_SUBJECTS = [
    "PHD_DATA_PREPARE", "PHD_DATA_PREPARE_KR", "PHD_DATA_PREPARE_TABLE1", "PHD_DATA_PREPARE_COST",
    "PHD_DATA_SENDING", "PHD_DATA_SENDING_TABLE1", "PHD_DATA_SENDING_COST", "PHD_DATA_CONFIRM",
    "PHD_CURATOR_AU", "PHD_CURATOR_PEU", "PHD_CURATOR_PAO", "PHD_RESET_STATUS",
    "PHD_ADMIN", "PHD_ADMIN_ALL",
]


@mcp.tool()
def grant_rights(id: str, subjects: list[str] | str | None = None, rights: str = "Write",
                 dry_run: bool = True) -> str:
    """Выдать права на объект репозитория субъектам (ролям/группам/пользователям).

    * `id` — идентификатор объекта (например `PRX_ANALYSIS_TEP_BUTTON_OK`);
    * `subjects` — имена субъектов безопасности: список или строка через запятую;
      по умолчанию — список ролей из постановки ТЭП (PHD_DATA_*, PHD_CURATOR_*, PHD_ADMIN…);
    * `rights` — права через запятую: `All` / `Read` / `Write` / `Access` / `Delete`;
      по умолчанию `Write` («изменение данных объекта»);
    * `dry_run=True` — только показать, что будет изменено (по умолчанию).

    Существующий разрешающий ACE дополняется маской, иначе создаётся новый (`AccessAllowed`);
    запреты (AccessDenied) не трогаются — права только добавляются. Нужен мост с `--allow-write`.
    """
    ident = (id or "").strip()
    if not ident:
        return "Нужен параметр id (идентификатор объекта репозитория)."
    if subjects is None:
        names = list(_GRANT_RIGHTS_DEFAULT_SUBJECTS)
    elif isinstance(subjects, str):
        names = [part.strip() for part in subjects.replace("\\n", ",").replace(";", ",").split(",") if part.strip()]
    else:
        names = [str(part).strip() for part in subjects if str(part).strip()]
    if not names:
        return "Пустой список субъектов."
    client = _bridge_or_message()
    if isinstance(client, str):
        return client
    try:
        result = client.grant_rights(ident, names, rights=rights, dry_run=dry_run)
    except BridgeError as exc:
        return f"Не удалось выдать права: {_bridge_error_text(exc)}"

    lines = [f"# Права на `{ident}`", ""]
    lines.append(f"* права: **{result.get('rights')}** (маска {result.get('mask')})")
    lines.append(f"* режим: {'**dry-run** (ничего не изменено)' if result.get('dry_run') else 'изменения применены'}")
    lines.append("")
    for item in result.get("subjects", []):
        sid = item.get("sid", "")
        before = item.get("before", 0)
        after = item.get("after", 0)
        action = item.get("action", "")
        kind = "было" if action == "update" else "новая запись"
        lines.append(f"* **{item.get('subject')}** ({sid}): маска {before} → {after} ({kind})")
    for missing in result.get("missing", []):
        lines.append(f"* ⚠ субъект не найден: **{missing}**")
    groups = result.get("available_groups") or []
    if groups:
        lines.append("")
        lines.append("Группы репозитория: " + ", ".join(groups))
    lines.append("")
    if result.get("dry_run"):
        lines.append("Чтобы применить: `grant_rights(id=..., dry_run=False)`.")
    else:
        changed = result.get("changed") or []
        lines.append(f"Изменено: {len(changed)}." if changed else "Изменений нет (права уже были).")
    return "\\n".join(lines)


'''
    s = s.replace(anchor4, tool + anchor4, 1)
    write(sp, s)
    print('server.py: grant_rights tool added')
else:
    print('server.py: already has grant_rights')

print('done')
