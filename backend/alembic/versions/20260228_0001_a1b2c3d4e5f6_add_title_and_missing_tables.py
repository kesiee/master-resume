"""add title to master_resumes and create missing tables

Revision ID: a1b2c3d4e5f6
Revises: 5b604d3a52dd
Create Date: 2026-02-28 00:01:00.000000+00:00

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = '5b604d3a52dd'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing title column to master_resumes (idempotent)
    op.execute("ALTER TABLE master_resumes ADD COLUMN IF NOT EXISTS title VARCHAR")

    # Create generated_resumes table if it doesn't exist
    op.execute("""
        CREATE TABLE IF NOT EXISTS generated_resumes (
            id UUID NOT NULL,
            user_id UUID NOT NULL,
            master_resume_id UUID NOT NULL,
            title VARCHAR,
            jd_text TEXT NOT NULL,
            jd_analysis JSONB,
            generated_content JSONB,
            latex_source TEXT,
            pdf_path VARCHAR,
            status VARCHAR NOT NULL DEFAULT 'pending',
            error_message TEXT,
            created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
            updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
            PRIMARY KEY (id),
            FOREIGN KEY (master_resume_id) REFERENCES master_resumes (id)
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS ix_generated_resumes_user_id ON generated_resumes (user_id)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_generated_resumes_master_resume_id ON generated_resumes (master_resume_id)")

    # Create usage_tracking table if it doesn't exist
    op.execute("""
        CREATE TABLE IF NOT EXISTS usage_tracking (
            id UUID NOT NULL,
            user_id UUID NOT NULL,
            action_type VARCHAR NOT NULL,
            extra_data JSONB,
            created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
            PRIMARY KEY (id)
        )
    """)
    op.execute("CREATE INDEX IF NOT EXISTS ix_usage_tracking_user_id ON usage_tracking (user_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_usage_tracking_user_id")
    op.execute("DROP TABLE IF EXISTS usage_tracking")
    op.execute("DROP INDEX IF EXISTS ix_generated_resumes_master_resume_id")
    op.execute("DROP INDEX IF EXISTS ix_generated_resumes_user_id")
    op.execute("DROP TABLE IF EXISTS generated_resumes")
    op.execute("ALTER TABLE master_resumes DROP COLUMN IF EXISTS title")
