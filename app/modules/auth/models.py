from app.db.base import Base
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime, UTC

class User(Base):
    __tablename__ = "users_table"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    # Add other fields as needed4
    created_at = Column(DateTime, default=datetime.now(UTC))
    updated_at = Column(DateTime, default=datetime.now(UTC), onupdate=datetime.now(UTC))
    is_active = Column(Boolean, default=True)
