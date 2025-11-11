import argparse
from faker import Faker
from app.db import engine, SessionLocal
from app import models
from datetime import datetime, timedelta
import random

fake = Faker()

parser = argparse.ArgumentParser()
parser.add_argument('--count', type=int, default=1000, help='Number of dummy records to generate')
args = parser.parse_args()

models.Base.metadata.create_all(bind=engine)

count = args.count
session = SessionLocal()

batch = []
BATCH_SIZE = 500

try:
    for i in range(count):
        subj = random.choice([
            f"Big Sale on {fake.word().title()}",
            f"Your {fake.word().title()} invoice",
            f"{fake.company()} Monthly Newsletter",
            f"Limited time discount: {fake.word().title()}",
            f"Order confirmation #{fake.random_number(digits=6)}"
        ])
        sender = random.choice([
            f"marketing@{fake.domain_name()}",
            f"billing@{fake.domain_name()}",
            f"news@{fake.domain_name()}",
            f"support@{fake.domain_name()}"
        ])
        body = fake.paragraph(nb_sentences=4)
        rec = models.EmailRecord(
            subject=subj,
            sender=sender,
            body=body,
            received_date=fake.date_time_between(start_date='-365d', end_date='now'),
            classification=None,
            sentiment=None,
            confidence=0.0
        )
        batch.append(rec)

        if len(batch) >= BATCH_SIZE:
            session.bulk_save_objects(batch)
            session.commit()
            batch = []

    if batch:
        session.bulk_save_objects(batch)
        session.commit()
finally:
    session.close()

print(f"Inserted {count} dummy records")
