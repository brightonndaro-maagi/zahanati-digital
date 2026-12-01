"""licence documents uploaded by pharmacies and doctors (spec 1, 9)

Chat messages, clinical notes and medical-record descriptions are now encrypted by the application
(EncryptedText); their columns stay TEXT, so no schema change is needed for them. Encrypt rows written
before this version with:  flask encrypt-health-data

Revision ID: d9e4c3f00009
Revises: c8d3b2e00008
"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "d9e4c3f00009"
down_revision = "c8d3b2e00008"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('licence_documents',
    sa.Column('id', sa.Uuid(as_uuid=False), nullable=False),
    sa.Column('user_id', sa.Uuid(as_uuid=False), nullable=False),
    sa.Column('storage_key', sa.String(length=80), nullable=True),
    sa.Column('content_type', sa.String(length=30), nullable=False),
    sa.Column('size_bytes', sa.Integer(), nullable=False),
    sa.Column('note', sa.String(length=150), nullable=True),
    sa.Column('uploaded_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('storage_key')
    )
    with op.batch_alter_table('licence_documents', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_licence_documents_user_id'), ['user_id'], unique=False)


def downgrade():
    with op.batch_alter_table('licence_documents', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_licence_documents_user_id'))
    op.drop_table('licence_documents')
