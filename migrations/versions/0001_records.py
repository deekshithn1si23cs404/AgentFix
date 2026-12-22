"""Create durable typed record envelope."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Existing native development databases may already have the initial table.
    if not sa.inspect(op.get_bind()).has_table("records"):
        op.create_table(
            "records",
            sa.Column("kind", sa.String(40), primary_key=True),
            sa.Column("id", sa.String(128), primary_key=True),
            sa.Column("payload", sa.JSON().with_variant(JSONB, "postgresql"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )


def downgrade():
    op.drop_table("records")
