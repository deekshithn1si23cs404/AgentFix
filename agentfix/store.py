from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, String, create_engine, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Record(Base):
    __tablename__ = "records"
    kind: Mapped[str] = mapped_column(String(40), primary_key=True)
    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    payload: Mapped[dict] = mapped_column(JSON().with_variant(JSONB, "postgresql"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))


class Store:
    def __init__(self, url):
        self.engine = create_engine(
            url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {}, pool_pre_ping=True
        )
        Base.metadata.create_all(self.engine)

    def get(self, kind, id):
        with Session(self.engine) as s:
            row = s.get(Record, (kind, id))
            return row.payload if row else None

    def put(self, kind, id, payload):
        with Session(self.engine) as s:
            s.merge(Record(kind=kind, id=id, payload=payload, updated_at=datetime.now(UTC)))
            s.commit()

    def create(self, kind, id, payload):
        from sqlalchemy.exc import IntegrityError

        with Session(self.engine) as s:
            s.add(Record(kind=kind, id=id, payload=payload))
            try:
                s.commit()
                return True
            except IntegrityError:
                s.rollback()
                return False

    def list(self, kind, limit=100, offset=0):
        with Session(self.engine) as s:
            return [
                r.payload
                for r in s.scalars(
                    select(Record)
                    .where(Record.kind == kind)
                    .order_by(Record.updated_at.desc())
                    .offset(offset)
                    .limit(limit)
                )
            ]
