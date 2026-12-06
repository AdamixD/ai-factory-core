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
-- Dialect: PostgreSQL 16. Logical names, meanings, data classes and rules are in COMMENT ON.
-- erwin Data Modeler: Reverse Engineer, model type Logical/Physical, database PostgreSQL, from this script.

CREATE TABLE category (
    id uuid NOT NULL,
    name text NOT NULL,
    CONSTRAINT pk_category PRIMARY KEY (id),
    CONSTRAINT uk_category_name UNIQUE (name),
    CONSTRAINT ck_category_name CHECK (char_length(name) BETWEEN 1 AND 100)
);
COMMENT ON TABLE category IS 'Category: A group of items.';
COMMENT ON COLUMN category.id IS 'ID: Identifier of the category.';
COMMENT ON COLUMN category.name IS 'Name: Name shown in lists.';

CREATE TABLE item (
    id uuid NOT NULL,
    category_id uuid NOT NULL,
    name text NOT NULL,
    note text,
    share numeric(6,3) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    CONSTRAINT pk_item PRIMARY KEY (id),
    CONSTRAINT uk_item_name UNIQUE (name),
    CONSTRAINT ck_item_name CHECK (char_length(name) BETWEEN 1 AND 100),
    CONSTRAINT ck_item_note CHECK (char_length(note) BETWEEN 1 AND 500),
    CONSTRAINT ck_item_share CHECK (share BETWEEN 0 AND 100)
);
COMMENT ON TABLE item IS 'Item: A thing stored by the golden slice.';
COMMENT ON COLUMN item.id IS 'ID: Identifier of the item.';
COMMENT ON COLUMN item.category_id IS 'Category ID: The category of the item.';
COMMENT ON COLUMN item.name IS 'Name: Name of the item.';
COMMENT ON COLUMN item.note IS 'Note: Optional free text.';
COMMENT ON COLUMN item.share IS 'Share: Share in percent, up to three decimals (ADR-0051).';
COMMENT ON COLUMN item.created_at IS 'Created At: When the item was created.';

ALTER TABLE item ADD CONSTRAINT fk_item_category FOREIGN KEY (category_id) REFERENCES category (id) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_item_category ON item IS 'Category groups Item; Item belongs to Category. Cardinality 1 : 0..n.';
"""


def upgrade() -> None:
    op.execute(SCHEMA)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS item CASCADE")
    op.execute("DROP TABLE IF EXISTS category CASCADE")
