import os
import json
import uuid
from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime, Text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://reports_user:reports_pass@reports-db:5432/reports_db")

engine  = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Report(Base):
    __tablename__ = "reports"

    id              = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id     = Column(String, nullable=False, unique=True, index=True)
    resumo          = Column(Text, nullable=False)
    componentes     = Column(Text, default="[]")  # JSON serializado
    riscos          = Column(Text, default="[]")
    recomendacoes   = Column(Text, default="[]")
    created_at      = Column(DateTime, default=datetime.utcnow)


def create_tables():
    Base.metadata.create_all(bind=engine)
