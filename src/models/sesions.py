from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from src.database.config import Base


class SessionDB(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String, nullable=False)
    user_agent = Column(String, nullable=False)
    session_token = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
