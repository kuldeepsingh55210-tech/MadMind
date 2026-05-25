"""nullable conversation user_id

Revision ID: 0002
Revises: 0001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None

def upgrade():
    op.alter_column('conversations', 'user_id',
               existing_type=postgresql.UUID(as_uuid=True),
               nullable=True)

def downgrade():
    op.alter_column('conversations', 'user_id',
               existing_type=postgresql.UUID(as_uuid=True),
               nullable=False)
