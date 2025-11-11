from sqlalchemy import Column, Integer, String, DateTime, Float, Text
from sqlalchemy.sql import func
from .db import Base

class EmailRecord(Base):
    __tablename__ = 'emails'
    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String(512))
    sender = Column(String(256), index=True)
    body = Column(Text)
    received_date = Column(DateTime, server_default=func.now(), nullable=True)

    classification = Column(String(64), index=True, nullable=True)
    sentiment = Column(String(32), index=True, nullable=True)
    confidence = Column(Float, nullable=True)
