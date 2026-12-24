"""Create pilot tables. No direct browser reads of private tables."""

from alembic import op
from app.db import Base

revision = "v1"
down_revision = None


def upgrade():
    bind = op.get_bind()
    Base.metadata.create_all(bind)
    if bind.dialect.name != "postgresql":
        return
    for t in Base.metadata.sorted_tables:
        op.execute(f'ALTER TABLE "{t.name}" ENABLE ROW LEVEL SECURITY')
    # Supabase clients receive opaque change notifications only.
    op.execute("""DO $$ BEGIN
      IF EXISTS (SELECT FROM pg_roles WHERE rolname='authenticated') AND to_regprocedure('auth.jwt()') IS NOT NULL THEN
        GRANT SELECT ON rescue_signals TO authenticated;
        CREATE POLICY staff_signals ON rescue_signals FOR SELECT TO authenticated
        USING (tenant = (select auth.jwt()->'app_metadata'->>'tenant')
        AND (select auth.jwt()->'app_metadata'->>'role') IN ('agent','admin'));
      END IF;
      IF EXISTS (SELECT FROM pg_publication WHERE pubname='supabase_realtime' AND NOT puballtables)
       AND NOT EXISTS (SELECT FROM pg_publication_tables WHERE pubname='supabase_realtime' AND tablename='rescue_signals') THEN
        ALTER PUBLICATION supabase_realtime ADD TABLE rescue_signals;
      END IF;
    END $$""")


def downgrade():
    raise RuntimeError(
        "Destructive downgrades are disabled. Restore a reviewed backup."
    )
