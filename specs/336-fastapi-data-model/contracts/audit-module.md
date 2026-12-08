# Interface: `api/app/core/audit.py` (managed)

```python
SYSTEM_SUBJECT = "system"

class AuditError(RuntimeError): ...          # a write that cannot be attributed

def audited_session(
    session: Annotated[Session, Depends(get_session)],
    principal: Annotated[Principal, Depends(current_principal)],
) -> Session: ...                            # binds the principal; 403 for subject "system"

AuditedSession = Annotated[Session, Depends(audited_session)]

def bind(session: Session, principal: Principal) -> Session: ...   # outside a request (tests)
def system_session(session: Session) -> Session: ...               # jobs: the system user
def user_key(session: Session) -> int: ...   # the bound caller's key (resolved once, inserted on first sight)
```

Behaviour on flush, for every row whose mapped table has `<prefix>_create_by_<user>_key`:

| Row | Columns set |
|---|---|
| new | `<prefix>_create_by_<user>_key`, `<prefix>_update_by_<user>_key` = `user_key(session)` (timestamps from `DEFAULT now()`) |
| changed (`session.is_modified`) | `<prefix>_update_by_<user>_key` = `user_key(session)`, `<prefix>_update_ts` = `now()` |
| unchanged, deleted, or without audit columns | nothing |

Errors (`AuditError`): no principal and no system session bound; the system user missing; a
`NOT NULL` column of the user table that the helper cannot fill (named).

Configuration: `AUDIT_PREFIX` and `USER_TABLE` in the product's `app/core/db.py` (defaults `audit`,
`app_user`); `tests/test_audit.py` fails when they differ from `docs/generated/data-model/model.json`.

Use in a service:

```python
class ItemService:
    def __init__(self, session: AuditedSession) -> None:
        self.session = session
```
