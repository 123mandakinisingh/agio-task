from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from . import db, crud, nlp, models, schemas
from .db import engine
from .config import PAGE_SIZE
from fastapi.middleware.cors import CORSMiddleware

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Marketing Campaign Insight API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# dependency
def get_db_dep():
    dbs = db.SessionLocal()
    try:
        yield dbs
    finally:
        dbs.close()

@app.post('/analyze', response_model=schemas.AnalyzeOut)
async def analyze(payload: schemas.EmailIn, db: Session = Depends(get_db_dep)):
    # combine subject + body for classification/sentiment
    combined = (payload.subject or "") + "\n" + (payload.body or "")
    classification, class_conf = nlp.classify_text(combined)
    sentiment, sent_conf = nlp.sentiment_text(combined)
    try:
        rec = crud.create_email(db=db, subject=payload.subject, sender=payload.sender, body=payload.body, received_date=payload.received_date, classification=classification, sentiment=sentiment, confidence=max(class_conf, sent_conf))
    except Exception as e:
        raise HTTPException(status_code=500, detail="DB insert failed")
    return schemas.AnalyzeOut(classification=classification, sentiment=sentiment, confidence=max(class_conf, sent_conf))


@app.get('/emails')
def list_emails(page: int = Query(1, ge=1), page_size: int = Query(PAGE_SIZE, ge=1, le=200), sender: str = None, sentiment: str = None, db: Session = Depends(get_db_dep)):
    skip = (page - 1) * page_size
    items, total = crud.get_emails_paginated(db, skip=skip, limit=page_size, sender=sender, sentiment=sentiment)
    # SQLAlchemy objects are not JSON serializable by default; convert
    results = []
    for it in items:
        results.append({
            "id": it.id,
            "subject": it.subject,
            "sender": it.sender,
            "body": it.body,
            "received_date": it.received_date.isoformat() if it.received_date else None,
            "classification": it.classification,
            "sentiment": it.sentiment,
            "confidence": it.confidence
        })
    return {"page": page, "page_size": page_size, "total": total, "items": results}
