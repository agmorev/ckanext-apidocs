"""Store the OpenAPI document as json instead of jsonb.

``jsonb`` does not preserve the order of the object keys, so the document was
served with every key sorted alphabetically. The PostgreSQL ``json`` type keeps
the exact text of the document, including the key order, so the sysadmin can
control the order of the objects in the served documentation.

Revision ID: b2e4f6a8c0d1
Revises: a1c3f7d92b4e
Create Date: 2026-12-16 18:30:00.000000

"""

from alembic import op
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.dialects.postgresql import JSONB

# revision identifiers, used by Alembic.
revision = "b2e4f6a8c0d1"
down_revision = "a1c3f7d92b4e"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        "apidocs_schema",
        "definition",
        type_=JSON(),
        existing_type=JSONB(),
        existing_nullable=False,
        postgresql_using="definition::json",
    )


def downgrade():
    op.alter_column(
        "apidocs_schema",
        "definition",
        type_=JSONB(),
        existing_type=JSON(),
        existing_nullable=False,
        postgresql_using="definition::jsonb",
    )
