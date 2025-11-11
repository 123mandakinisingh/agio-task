# Marketing Campaign Insight & Sentiment Analysis Microservice

## What it does
- Accepts marketing email data via API `/analyze`
- Classifies campaign type (Promotional / Newsletter / Transactional) using configurable keyword scoring (or extendable to ML)
- Performs sentiment analysis (Azure optional, TextBlob fallback)
- Stores results in SQLite/Postgres via SQLAlchemy
- Streamlit dashboard to view results and charts
- Script to generate dummy data efficiently (10k records)

## Quick start (local)
1. Copy `.env.example` → `.env` and edit as needed.
2. Create virtualenv and install:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
