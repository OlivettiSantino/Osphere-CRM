"""${message}

Revisión: ${up_revision}
Anterior: ${down_revision | comma,n}
"""

from collections.abc import Sequence

from alembic import op
${imports if imports else ""}

revision: str = ${repr(up_revision)}
down_revision: str | None = ${repr(down_revision)}
branch_labels: str | Sequence[str] | None = ${repr(branch_labels)}
depends_on: str | Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    # En producción no se migra hacia atrás: se vuelve a la imagen anterior (Fase 4, sección 13).
    ${downgrades if downgrades else "raise NotImplementedError('Sin migración hacia atrás')"}
