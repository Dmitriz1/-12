from alembic import op

revision = "8d217a93f105"
down_revision = "32b2164239af"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index("ix_transactions_user_created", "transactions", ["user_id", "created_at"], if_not_exists=True)


def downgrade():
    op.drop_index("ix_transactions_user_created", table_name="transactions")
