"""add_performance_indexes

Revision ID: 442369c3e6a9
Revises: dffc6ee54132
Create Date: 2026-05-10 16:45:25.303389

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '442369c3e6a9'
down_revision: Union[str, Sequence[str], None] = 'dffc6ee54132'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add performance indexes for frequently queried columns."""
    # Products table indexes
    op.create_index('ix_products_created_at', 'products', ['created_at'], unique=False)

    # Orders table indexes
    op.create_index('ix_orders_user_id', 'orders', ['user_id'], unique=False)
    op.create_index('ix_orders_status', 'orders', ['status'], unique=False)
    op.create_index('ix_orders_created_at', 'orders', ['created_at'], unique=False)

    # Composite index for user order history (user_id + created_at for sorting)
    op.create_index('ix_orders_user_created', 'orders', ['user_id', 'created_at'], unique=False)

    # Order items table indexes
    op.create_index('ix_order_items_order_id', 'order_items', ['order_id'], unique=False)
    op.create_index('ix_order_items_product_id', 'order_items', ['product_id'], unique=False)


def downgrade() -> None:
    """Remove performance indexes."""
    # Drop order items indexes
    op.drop_index('ix_order_items_product_id', table_name='order_items')
    op.drop_index('ix_order_items_order_id', table_name='order_items')

    # Drop orders indexes
    op.drop_index('ix_orders_user_created', table_name='orders')
    op.drop_index('ix_orders_created_at', table_name='orders')
    op.drop_index('ix_orders_status', table_name='orders')
    op.drop_index('ix_orders_user_id', table_name='orders')

    # Drop products indexes
    op.drop_index('ix_products_created_at', table_name='products')
