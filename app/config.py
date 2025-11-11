from pathlib import Path
from dotenv import load_dotenv
import os
import json

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_URL = os.getenv('DATABASE_URL')
AZURE_ENDPOINT = os.getenv('AZURE_SENTIMENT_ENDPOINT') 
AZURE_KEY = os.getenv('AZURE_SENTIMENT_KEY') 
PAGE_SIZE = int(os.getenv('PAGE_SIZE'))

# Keyword maps - editable; not hardcoded inside functions
KEYWORDS = {
    "promotional": ["offer", "sale", "discount", "save", "coupon", "deal", "buy now", "limited time"],
    "newsletter": ["newsletter", "update", "digest", "news", "monthly", "edition"],
    "transactional": ["invoice", "receipt", "order", "shipping", "confirmation", "invoice #"]
}

# normalize
for k, v in list(KEYWORDS.items()):
    KEYWORDS[k] = [w.lower() for w in v]
