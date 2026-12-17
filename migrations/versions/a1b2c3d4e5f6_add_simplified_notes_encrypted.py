"""add simplified_notes_encrypted to appointments

Revision ID: a1b2c3d4e5f6
Revises: 48460863d8b6
Create Date: 2026-12-17 19:26:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = '48460863d8b6'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('appointments', sa.Column('simplified_notes_encrypted', sa.Text(), nullable=True))


def downgrade():
    op.drop_column('appointments', 'simplified_notes_encrypted')
