from sqlalchemy.orm import Session
from . import models
from typing import Optional, Tuple, List

def create_email(db: Session, subject: str, sender: str, body: str, received_date=None, classification=None, sentiment=None, confidence: float = 0.0):
    rec = models.EmailRecord(
        subject=subject,
        sender=sender,
        body=body,
        received_date=received_date,
        classification=classification,
        sentiment=sentiment,
        confidence=confidence
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec

def get_emails_paginated(db: Session, skip: int = 0, limit: int = 20, sender: Optional[str] = None, sentiment: Optional[str] = None) -> Tuple[List[models.EmailRecord], int]:
    q = db.query(models.EmailRecord)
    if sender:
        q = q.filter(models.EmailRecord.sender == sender)
    if sentiment:
        q = q.filter(models.EmailRecord.sentiment == sentiment)
    total = q.count()
    items = q.order_by(models.EmailRecord.received_date.desc()).offset(skip).limit(limit).all()
    return items, total

