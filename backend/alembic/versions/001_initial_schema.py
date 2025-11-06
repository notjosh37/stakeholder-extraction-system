"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-11-05 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create stakeholders table
    op.create_table(
        'stakeholders',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('type', sa.Enum('community', 'indigenous', 'ngo', 'government', 'industry', 'academic', 'media', 'other', name='stakeholdertypeenum'), nullable=False),
        sa.Column('organization', sa.String(length=255), nullable=True),
        sa.Column('role', sa.String(length=255), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('phone', sa.String(length=50), nullable=True),
        sa.Column('location', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('additional_info', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_stakeholders_name'), 'stakeholders', ['name'], unique=False)
    op.create_index(op.f('ix_stakeholders_type'), 'stakeholders', ['type'], unique=False)

    # Create documents table
    op.create_table(
        'documents',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('filename', sa.String(length=500), nullable=False),
        sa.Column('file_path', sa.String(length=1000), nullable=False),
        sa.Column('file_type', sa.String(length=50), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('upload_date', sa.DateTime(), nullable=False),
        sa.Column('processed', sa.Boolean(), nullable=False),
        sa.Column('processing_started_at', sa.DateTime(), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(), nullable=True),
        sa.Column('processing_error', sa.Text(), nullable=True),
        sa.Column('extracted_text', sa.Text(), nullable=True),
        sa.Column('doc_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )

    # Create communications table
    op.create_table(
        'communications',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('document_id', sa.Integer(), nullable=False),
        sa.Column('communication_type', sa.Enum('email', 'letter', 'meeting_minutes', 'phone_call', 'survey_response', 'public_consultation', 'grievance', 'other', name='communicationtypeenum'), nullable=False),
        sa.Column('subject', sa.String(length=500), nullable=True),
        sa.Column('communication_date', sa.DateTime(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('key_points', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('overall_sentiment', sa.Enum('positive', 'neutral', 'negative', 'concerned', 'angry', 'supportive', name='sentimentenum'), nullable=True),
        sa.Column('sentiment_confidence', sa.Float(), nullable=True),
        sa.Column('concerns_level', sa.String(length=20), nullable=True),
        sa.Column('requires_immediate_attention', sa.Boolean(), nullable=False),
        sa.Column('contains_grievance', sa.Boolean(), nullable=False),
        sa.Column('follow_up_required', sa.Boolean(), nullable=False),
        sa.Column('extraction_timestamp', sa.DateTime(), nullable=False),
        sa.Column('overall_confidence', sa.Float(), nullable=False),
        sa.Column('full_extraction_result', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('reviewed_by', sa.String(length=255), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['document_id'], ['documents.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_communications_communication_date'), 'communications', ['communication_date'], unique=False)
    op.create_index(op.f('ix_communications_communication_type'), 'communications', ['communication_type'], unique=False)
    op.create_index(op.f('ix_communications_contains_grievance'), 'communications', ['contains_grievance'], unique=False)
    op.create_index(op.f('ix_communications_overall_sentiment'), 'communications', ['overall_sentiment'], unique=False)
    op.create_index(op.f('ix_communications_requires_immediate_attention'), 'communications', ['requires_immediate_attention'], unique=False)

    # Create communication_stakeholders table
    op.create_table(
        'communication_stakeholders',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('communication_id', sa.Integer(), nullable=False),
        sa.Column('stakeholder_id', sa.Integer(), nullable=False),
        sa.Column('role_in_communication', sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(['communication_id'], ['communications.id'], ),
        sa.ForeignKeyConstraint(['stakeholder_id'], ['stakeholders.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create issues table
    op.create_table(
        'issues',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('communication_id', sa.Integer(), nullable=False),
        sa.Column('raised_by_id', sa.Integer(), nullable=True),
        sa.Column('category', sa.Enum('environmental', 'social', 'economic', 'regulatory', 'health_safety', 'cultural', 'land_rights', 'other', name='issuecategoryenum'), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('severity', sa.Enum('low', 'medium', 'high', 'critical', name='issueseverityenum'), nullable=True),
        sa.Column('affected_location', sa.String(length=500), nullable=True),
        sa.Column('supporting_evidence', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('resolution_notes', sa.Text(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['communication_id'], ['communications.id'], ),
        sa.ForeignKeyConstraint(['raised_by_id'], ['stakeholders.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_issues_category'), 'issues', ['category'], unique=False)
    op.create_index(op.f('ix_issues_severity'), 'issues', ['severity'], unique=False)
    op.create_index(op.f('ix_issues_status'), 'issues', ['status'], unique=False)

    # Create commitments table
    op.create_table(
        'commitments',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('communication_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('responsible_party', sa.String(length=255), nullable=False),
        sa.Column('deadline', sa.DateTime(), nullable=True),
        sa.Column('deadline_text', sa.String(length=500), nullable=True),
        sa.Column('verification_method', sa.Text(), nullable=True),
        sa.Column('status', sa.Enum('pending', 'in_progress', 'completed', 'overdue', 'cancelled', name='commitmentstatusenum'), nullable=False),
        sa.Column('completion_notes', sa.Text(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['communication_id'], ['communications.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_commitments_deadline'), 'commitments', ['deadline'], unique=False)
    op.create_index(op.f('ix_commitments_status'), 'commitments', ['status'], unique=False)

    # Create action_items table
    op.create_table(
        'action_items',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('communication_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('assignee', sa.String(length=255), nullable=True),
        sa.Column('deadline', sa.DateTime(), nullable=True),
        sa.Column('deadline_text', sa.String(length=500), nullable=True),
        sa.Column('priority', sa.String(length=20), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('completion_notes', sa.Text(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['communication_id'], ['communications.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_action_items_assignee'), 'action_items', ['assignee'], unique=False)
    op.create_index(op.f('ix_action_items_deadline'), 'action_items', ['deadline'], unique=False)
    op.create_index(op.f('ix_action_items_priority'), 'action_items', ['priority'], unique=False)
    op.create_index(op.f('ix_action_items_status'), 'action_items', ['status'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_action_items_status'), table_name='action_items')
    op.drop_index(op.f('ix_action_items_priority'), table_name='action_items')
    op.drop_index(op.f('ix_action_items_deadline'), table_name='action_items')
    op.drop_index(op.f('ix_action_items_assignee'), table_name='action_items')
    op.drop_table('action_items')
    op.drop_index(op.f('ix_commitments_status'), table_name='commitments')
    op.drop_index(op.f('ix_commitments_deadline'), table_name='commitments')
    op.drop_table('commitments')
    op.drop_index(op.f('ix_issues_status'), table_name='issues')
    op.drop_index(op.f('ix_issues_severity'), table_name='issues')
    op.drop_index(op.f('ix_issues_category'), table_name='issues')
    op.drop_table('issues')
    op.drop_table('communication_stakeholders')
    op.drop_index(op.f('ix_communications_requires_immediate_attention'), table_name='communications')
    op.drop_index(op.f('ix_communications_overall_sentiment'), table_name='communications')
    op.drop_index(op.f('ix_communications_contains_grievance'), table_name='communications')
    op.drop_index(op.f('ix_communications_communication_type'), table_name='communications')
    op.drop_index(op.f('ix_communications_communication_date'), table_name='communications')
    op.drop_table('communications')
    op.drop_table('documents')
    op.drop_index(op.f('ix_stakeholders_type'), table_name='stakeholders')
    op.drop_index(op.f('ix_stakeholders_name'), table_name='stakeholders')
    op.drop_table('stakeholders')
