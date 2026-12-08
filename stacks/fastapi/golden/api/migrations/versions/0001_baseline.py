"""Baseline: docs/generated/schema.sql as of this migration (frozen copy, ADR-0039).

Revision ID: 0001
Revises:
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SCHEMA = """\
-- Generated from docs/data-model.md by scripts/data_model_ddl.py. Do not edit: change the model and regenerate.
-- Dialect: PostgreSQL 16. Logical names, definitions, data classes and rules are in COMMENT ON.
-- The erwin export package of this model is docs/generated/data-model/ (scripts/data_model_package.py).

CREATE TABLE app_user (
    app_user_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    subject_id varchar(100) NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_app_user PRIMARY KEY (app_user_key),
    CONSTRAINT ak1_app_user UNIQUE (subject_id),
    CONSTRAINT ck_app_user_subject_id CHECK (char_length(subject_id) BETWEEN 1 AND 100)
);
COMMENT ON TABLE app_user IS 'App User: A person or application that calls the golden API with a bearer token, or the system user that the baseline migration seeds. Created by the API on the first write of the subject, by the system user, and never deleted.';
COMMENT ON COLUMN app_user.app_user_key IS 'App User Key: Surrogate key of the user.';
COMMENT ON COLUMN app_user.subject_id IS 'Subject Identifier: Subject of the caller in the identity provider''s tokens; system for the system user. Class: personal.';
COMMENT ON COLUMN app_user.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN app_user.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN app_user.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN app_user.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE category (
    category_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    category_uid uuid DEFAULT gen_random_uuid() NOT NULL,
    category_name varchar(200) NOT NULL,
    icon_bin bytea,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_category PRIMARY KEY (category_key),
    CONSTRAINT ak1_category UNIQUE (category_name),
    CONSTRAINT ak2_category UNIQUE (category_uid),
    CONSTRAINT ck_category_category_name CHECK (char_length(category_name) BETWEEN 1 AND 100)
);
COMMENT ON TABLE category IS 'Category: A group of items, kept by the golden slice while items belong to it.';
COMMENT ON COLUMN category.category_key IS 'Category Key: Surrogate key of the category.';
COMMENT ON COLUMN category.category_uid IS 'Category UID: Identifier of the category in the API.';
COMMENT ON COLUMN category.category_name IS 'Category Name: Name of the category shown in lists.';
COMMENT ON COLUMN category.icon_bin IS 'Icon Binary: Small image shown beside the category name; null when the category has none.';
COMMENT ON COLUMN category.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN category.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN category.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN category.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE item (
    item_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    item_uid uuid DEFAULT gen_random_uuid() NOT NULL,
    category_key bigint NOT NULL,
    item_name varchar(200) NOT NULL,
    note_desc varchar(4000),
    share_pct numeric(38,18) NOT NULL,
    attribute_json jsonb,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_item PRIMARY KEY (item_key),
    CONSTRAINT ak1_item UNIQUE (item_name),
    CONSTRAINT ak2_item UNIQUE (item_uid),
    CONSTRAINT ck_item_item_name CHECK (char_length(item_name) BETWEEN 1 AND 100),
    CONSTRAINT ck_item_note_desc CHECK (char_length(note_desc) BETWEEN 1 AND 500),
    CONSTRAINT ck_item_share_pct CHECK (share_pct BETWEEN 0 AND 100)
);
COMMENT ON TABLE item IS 'Item: A thing stored by the golden slice, with its share in percent; a draft until it has a note.';
COMMENT ON COLUMN item.item_key IS 'Item Key: Surrogate key of the item.';
COMMENT ON COLUMN item.item_uid IS 'Item UID: Identifier of the item in the API.';
COMMENT ON COLUMN item.category_key IS 'Category Key: The category the item belongs to.';
COMMENT ON COLUMN item.item_name IS 'Item Name: Name of the item.';
COMMENT ON COLUMN item.note_desc IS 'Note Description: Free text about the item; null while the item is a draft.';
COMMENT ON COLUMN item.share_pct IS 'Share Percent: Share of the item in percent; the API accepts at most three decimals.';
COMMENT ON COLUMN item.attribute_json IS 'Attribute JSON: Further attributes of the item as a JSON object; null when the item has none.';
COMMENT ON COLUMN item.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN item.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN item.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN item.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

ALTER TABLE item ADD CONSTRAINT fk_category_item FOREIGN KEY (category_key) REFERENCES category (category_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_category_item ON item IS 'Category groups Item; Item belongs to Category. Cardinality 1 : 0..n.';
ALTER TABLE app_user ADD CONSTRAINT fk_app_user_app_user_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_app_user_audit_create_by ON app_user IS 'App User creates App User; App User is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE app_user ADD CONSTRAINT fk_app_user_app_user_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_app_user_audit_update_by ON app_user IS 'App User last updates App User; App User is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE category ADD CONSTRAINT fk_app_user_category_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_category_audit_create_by ON category IS 'App User creates Category; Category is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE category ADD CONSTRAINT fk_app_user_category_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_category_audit_update_by ON category IS 'App User last updates Category; Category is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE item ADD CONSTRAINT fk_app_user_item_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_item_audit_create_by ON item IS 'App User creates Item; Item is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE item ADD CONSTRAINT fk_app_user_item_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_item_audit_update_by ON item IS 'App User last updates Item; Item is last updated by App User. Cardinality 1 : 0..n.';

CREATE INDEX if1_app_user ON app_user (audit_create_by_app_user_key);
CREATE INDEX if2_app_user ON app_user (audit_update_by_app_user_key);
CREATE INDEX if1_category ON category (audit_create_by_app_user_key);
CREATE INDEX if2_category ON category (audit_update_by_app_user_key);
CREATE INDEX if1_item ON item (category_key);
CREATE INDEX if2_item ON item (audit_create_by_app_user_key);
CREATE INDEX if3_item ON item (audit_update_by_app_user_key);
"""

# The system user (core US-32): app.core.audit attributes jobs and new users to it.
SEED = """\
INSERT INTO app_user (app_user_key, subject_id, audit_create_by_app_user_key, audit_update_by_app_user_key) OVERRIDING SYSTEM VALUE VALUES (1, 'system', 1, 1);
SELECT setval(pg_get_serial_sequence('app_user', 'app_user_key'), 1);
"""


def upgrade() -> None:
    op.execute(SCHEMA)
    op.execute(SEED)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS item CASCADE")
    op.execute("DROP TABLE IF EXISTS category CASCADE")
    op.execute("DROP TABLE IF EXISTS app_user CASCADE")
