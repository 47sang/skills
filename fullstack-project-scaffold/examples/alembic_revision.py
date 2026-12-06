"""Alembic 迁移书写约定样例。

这是按项目约定改写的样例模板，不是从仓库原文拷贝。
依据：参考项目根 CLAUDE.md 的迁移约定，以及 specs/01 的「新建表走自动生成、审查 diff」。

约定摘要：
- 目录在 backend/alembic/versions/；用 `make makemigration msg="描述"` 生成
- 生成后必须审查 diff，不要无视自动产出里的误删或误改
- 新字段必须有 server_default 或 nullable=True，避免已有行无法填充
- 重命名或数据搬迁须手写；不要指望 autogenerate 理解业务含义
- 迁移文件与对应代码、规格在同一功能分支里提交；合入 dev 时再 squash
- 回滚前单独评估数据是否已写入；不要假设 git revert 能安全带走迁移链
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

# revision identifiers，由 alembic revision 生成后保留。
revision = "0001_add_example_column"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "example_items",
        sa.Column(
            "status",
            sa.String(length=32),
            nullable=False,
            server_default="draft",
        ),
    )
    # 若不再需要默认值约束，可在回填完成后另开一次迁移再 drop_default。


def downgrade() -> None:
    op.drop_column("example_items", "status")
