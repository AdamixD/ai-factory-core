# Data model – golden

The logical relational model of the golden slice of the ai-factory-core stack package `fastapi`:
the tables that exercise every gate (core spec 195, core US-32), derived from
`docs/domain-model.md`. Not a product.

![Logical ER diagram](generated/data-model/Golden_logical.svg)
![Physical ER diagram](generated/data-model/Golden_physical.svg)

## Relationships

| Parent | Child | Foreign key | Type | Phrase (parent → child) | Phrase (child → parent) | Cardinality (parents per child : children per parent) | On delete |
|---|---|---|---|---|---|---|---|
| category | item | category_key | non-identifying | groups | belongs to | 1 : 0..n | restrict |

## app_user
**App User** – A person or application that calls the golden API with a bearer token, or the system user that the baseline migration seeds. Created by the API on the first write of the subject, by the system user, and never deleted.
Concept: user · System of record: identity provider
Kind: master · Subject areas: Users

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| app_user_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the user. | – |
| subject_id | Identifier | no | AK1 | – | length 1..100 | personal | Subject of the caller in the identity provider's tokens; system for the system user. | core US-32 |

## category
**Category** – A group of items, kept by the golden slice while items belong to it.
Concept: category · System of record: golden
Kind: master · Subject areas: Items · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| category_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the category. | – |
| category_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the category in the API. | – |
| category_name | Name | no | AK1 | – | length 1..100 | – | Name of the category shown in lists. | spec 195 |
| icon_bin | Binary | yes | – | – | – | – | Small image shown beside the category name; null when the category has none. | core US-32 |

## item
**Item** – A thing stored by the golden slice, with its share in percent; a draft until it has a note.
Concept: item · System of record: golden
Kind: master · Subject areas: Items · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| item_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the item. | – |
| item_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the item in the API. | – |
| category_key | Surrogate Key | no | FK | – | – | – | The category the item belongs to. | spec 195 |
| item_name | Name | no | AK1 | – | length 1..100 | – | Name of the item. | spec 195 |
| note_desc | Description | yes | – | – | length 1..500 | – | Free text about the item; null while the item is a draft. | spec 195 |
| share_pct | Percent | no | – | – | range 0..100 | – | Share of the item in percent; the API accepts at most three decimals. | spec 196; BR-01 |
| attribute_json | Structure | yes | – | – | – | – | Further attributes of the item as a JSON object; null when the item has none. | core US-32 |
| unit_code | Code | yes | – | Item Unit | – | – | Unit the item is measured in; null when the item has none. | eval |

## Validation rules

### Item Unit
List – Unit an item is measured in.

| Value | Display name |
|---|---|
| kg | Kilogram |
| l | Litre |
| pcs | Pieces |
