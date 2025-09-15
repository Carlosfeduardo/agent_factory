"""Add cost tracking fields to executions

Revision ID: 001_add_cost_tracking
Revises: 
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001_add_cost_tracking'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Add cost tracking fields to executions table"""
    
    # Add the new columns
    op.add_column('executions', sa.Column('input_tokens', sa.Integer(), nullable=True, default=0))
    op.add_column('executions', sa.Column('output_tokens', sa.Integer(), nullable=True, default=0))
    op.add_column('executions', sa.Column('total_cost_usd', sa.Float(), nullable=True, default=0.0))
    
    # Update existing records to have default values
    op.execute("UPDATE executions SET input_tokens = 0 WHERE input_tokens IS NULL")
    op.execute("UPDATE executions SET output_tokens = 0 WHERE output_tokens IS NULL")  
    op.execute("UPDATE executions SET total_cost_usd = 0.0 WHERE total_cost_usd IS NULL")


def downgrade():
    """Remove cost tracking fields from executions table"""
    
    op.drop_column('executions', 'total_cost_usd')
    op.drop_column('executions', 'output_tokens')
    op.drop_column('executions', 'input_tokens')
