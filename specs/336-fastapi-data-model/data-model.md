# Data model: US-32

The golden slice's logical model (G5), written in `stacks/fastapi/golden/docs/data-model.md` in the
convention; the generated audit columns (`audit_create_ts`, `audit_create_by_app_user_key`,
`audit_update_ts`, `audit_update_by_app_user_key`) follow every table (all three are `master`).

| Table | Column | Domain | Null | Key | Constraint | API name (`Item` / `ItemCreate`) |
|---|---|---|---|---|---|---|
| app_user | app_user_key | Surrogate Key | no | PK | – | – |
| app_user | subject_id | Identifier | no | AK1 | length 1..100 | – |
| category (exposed) | category_key | Surrogate Key | no | PK | – | – |
| category | category_uid | Public Identifier | no | AK2 | – | `categoryId` of an item |
| category | category_name | Name | no | AK1 | length 1..100 | – |
| category | icon_bin | Binary | yes | – | – | – (proves `bytea`) |
| item (exposed) | item_key | Surrogate Key | no | PK | – | – (list order) |
| item | item_uid | Public Identifier | no | AK2 | – | `id` (read-only) |
| item | category_key | Surrogate Key | no | FK | – | `categoryId` (the category's `category_uid`) |
| item | item_name | Name | no | AK1 | length 1..100 | `itemName` |
| item | note_desc | Description | yes | – | length 1..500 | `noteDesc` (null: a draft) |
| item | share_pct | Percent | no | – | range 0..100 | `sharePct` (`Percent3`) |
| item | attribute_json | Structure | yes | – | – | – (proves `jsonb`) |

Relationships: `category` 1 : 0..n `item` (non-identifying, restrict); the six audit relationships to
`app_user` are generated.

## Runtime entities

- **System user**: `app_user` row 1, `subject_id = 'system'`, its audit user columns 1; seeded by the
  baseline migration; creator of first-sight users and the actor of system sessions.
- **Audited session**: a `Session` whose `info` holds the bound principal (or the system marker) and,
  once resolved, the user key.

## State

- A user row: absent → created on the subject's first audited write (by the system user) → never
  changed by the helper afterwards.
- An item: a draft while `note_desc` is null (read only by `Item.Author`, `authz.py`).
