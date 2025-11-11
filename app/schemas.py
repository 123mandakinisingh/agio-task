from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EmailIn(BaseModel):
    subject: str
    sender: str
    body: str
    received_date: Optional[datetime] = None

class AnalyzeOut(BaseModel):
    classification: str
    sentiment: str
    confidence: float

class EmailOut(AnalyzeOut):
    id: int
    subject: str
    sender: str
    body: str
    received_date: Optional[datetime]

    class Config:
        orm_mode = True

