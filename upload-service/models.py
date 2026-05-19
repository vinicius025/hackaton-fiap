import os
import uuid
from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://upload_user:upload_pass@upload-db:5432/upload_db")

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Analysis(Base):
    __tablename__ = "analyses"

    id         = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename   = Column(String, nullable=False)
    file_path  = Column(String, nullable=False)
    status     = Column(String, nullable=False, default="RECEIVED")
    error_msg  = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


def create_tables():
    Base.metadata.create_all(bind=engine)
