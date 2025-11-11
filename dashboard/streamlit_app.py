import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(page_title="Marketing Campaign Insights", layout="wide")

API_BASE = st.secrets.get("API_BASE", "http://localhost:8000")

st.title("Marketing Campaign Insights")

col1, col2, col3 = st.columns([2,2,1])

with col1:
    sender_filter = st.text_input("Sender (exact match)")

with col2:
    sentiment_filter = st.selectbox("Sentiment", options=["", "Positive", "Neutral", "Negative"])

with col3:
    page = st.number_input("Page", min_value=1, value=1, step=1)
    page_size = st.number_input("Page size", min_value=5, max_value=200, value=20, step=5)

params = {"page": page, "page_size": page_size}
if sender_filter:
    params["sender"] = sender_filter
if sentiment_filter:
    params["sentiment"] = sentiment_filter

try:
    resp = requests.get(f"{API_BASE}/emails", params=params, timeout=6)
except Exception as e:
    st.error(f"Failed to connect to API at {API_BASE}: {e}")
    st.stop()

if resp.status_code != 200:
    st.error(f"API Error: {resp.status_code} - {resp.text}")
    st.stop()

data = resp.json()
items = data.get("items", [])
total = data.get("total", 0)

st.markdown(f"**Total records matching:** {total}")
if not items:
    st.info("No records on this page.")
else:
    df = pd.DataFrame(items)
    # show table
    df_display = df[["id", "subject", "sender", "classification", "sentiment", "confidence"]]
    st.dataframe(df_display, use_container_width=True)

    # sentiment distribution (Matplotlib)
    counts = df["sentiment"].value_counts()
    fig, ax = plt.subplots()
    counts.plot(kind="bar", ax=ax)
    ax.set_title("Sentiment distribution (current page)")
    ax.set_ylabel("Count")
    st.pyplot(fig)

    # simple stats
    st.markdown("### Quick stats")
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Records (page)", len(df))
    col_b.metric("Avg confidence", f"{df['confidence'].mean():.2f}")
    pos_pct = (df['sentiment'] == 'Positive').sum() / len(df) * 100
    col_c.metric("Positive % (page)", f"{pos_pct:.1f}%")
