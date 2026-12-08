
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    Text,
)

from app.db.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String(255), nullable=False)

    file_type = Column(String(20), nullable=False)

    chunk_count = Column(Integer, default=0)

    chunking_strategy = Column(String(50), nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )


class InterviewBooking(Base):
    __tablename__ = "interview_bookings"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    email = Column(String(255), nullable=False)

    interview_date = Column(String(20), nullable=False)

    interview_time = Column(String(20), nullable=False)

    status = Column(String(30), default="confirmed")

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
