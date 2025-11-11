from textblob import TextBlob
from typing import Tuple
from .config import KEYWORDS, AZURE_ENDPOINT, AZURE_KEY
import requests

def classify_text(text: str) -> Tuple[str, float]:
    """
    Classify into Promotional / Newsletter / Transactional using KEYWORDS mapping.
    Returns (label, confidence) where confidence is normalized score between 0..1.
    """
    txt = (text or "").lower()
    scores = {}
    for label, kws in KEYWORDS.items():
        s = 0
        for kw in kws:
            if kw in txt:
                s += txt.count(kw)
        scores[label] = s

    total = sum(scores.values())
    # fallback: if no keywords match, use heuristics (subject/body length or default)
    if total == 0:
        # heuristics: look for punctuation or presence of words
        if "dear" in txt or "hello" in txt:
            return "Newsletter", 0.4
        return "Newsletter", 0.3

    best_label, best_score = max(scores.items(), key=lambda kv: kv[1])
    confidence = best_score / total if total > 0 else 0.0

    label_map = {
        "promotional": "Promotional",
        "newsletter": "Newsletter",
        "transactional": "Transactional"
    }
    return label_map.get(best_label, best_label.capitalize()), float(confidence)


def sentiment_text(text: str) -> Tuple[str, float]:
    """
    Use Azure (if configured) else TextBlob.
    Returns (label, confidence)
    """
    txt = (text or "").strip()
    # Azure path
    if AZURE_ENDPOINT and AZURE_KEY:
        try:
            endpoint = AZURE_ENDPOINT.rstrip("/") + "/text/analytics/v3.1/sentiment"
            headers = {
                "Ocp-Apim-Subscription-Key": AZURE_KEY,
                "Content-Type": "application/json"
            }
            payload = {"documents": [{"id": "1", "language": "en", "text": txt}]}
            r = requests.post(endpoint, headers=headers, json=payload, timeout=8)
            r.raise_for_status()
            resp = r.json()
            doc = resp.get("documents", [])[0]
            if not doc:
                raise ValueError("No document returned")
            scores = doc.get("confidenceScores", {})
            pos = scores.get("positive", 0)
            neg = scores.get("negative", 0)
            neu = scores.get("neutral", 0)
            maxv = max(pos, neg, neu)
            if maxv == pos:
                return "Positive", float(pos)
            if maxv == neg:
                return "Negative", float(neg)
            return "Neutral", float(neu)
        except Exception:
            # fall through to TextBlob fallback
            pass

    # TextBlob fallback
    blob = TextBlob(txt)
    polarity = blob.sentiment.polarity  # -1 .. 1
    if polarity > 0.1:
        return "Positive", float(abs(polarity))
    if polarity < -0.1:
        return "Negative", float(abs(polarity))
    return "Neutral", float(abs(polarity))
