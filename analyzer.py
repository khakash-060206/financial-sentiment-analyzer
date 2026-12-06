from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET
from functools import lru_cache
from http.client import HTTPException
from threading import Lock
from typing import TYPE_CHECKING
from urllib.parse import urlencode

if TYPE_CHECKING:
    import pandas as pd

MODEL_NAME = "ProsusAI/finbert"
_model_load_lock = Lock()


class NewsFeedError(Exception):
    """Yahoo Finance did not return a readable RSS feed."""


@lru_cache(maxsize=1)
def _load_finbert():
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    return (
        AutoTokenizer.from_pretrained(MODEL_NAME),
        AutoModelForSequenceClassification.from_pretrained(MODEL_NAME),
    )


def fetch_financial_news(ticker: str) -> list:
    """Return up to ten usable Yahoo Finance headlines, in feed order."""
    query = urlencode({"s": ticker})
    url = f"https://finance.yahoo.com/rss/headline?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            payload = response.read()
    except (OSError, HTTPException) as error:
        raise NewsFeedError("Unable to read the news feed") from error

    try:
        root = ET.fromstring(payload)
    except (ET.ParseError, LookupError, ValueError) as error:
        raise NewsFeedError("Unable to read the news feed") from error

    channel = root.find("channel")
    if root.tag != "rss" or channel is None:
        raise NewsFeedError("Unable to read the news feed")

    headlines = []
    for item in channel.iterfind("item"):
        title = item.findtext("title", default="").strip()
        if not title:
            continue

        headlines.append({
            "Headline": title,
            "Published": item.findtext("pubDate", default="").strip(),
            "Link": item.findtext("link", default="").strip(),
        })
        if len(headlines) == 10:
            break

    return headlines


def analyze_sentiment(headlines_list: list) -> pd.DataFrame:
    """
    Takes a list of headlines, runs them through FinBERT, and returns a Pandas DataFrame 
    with positive, negative, and neutral probability scores.
    """
    import pandas as pd

    if not headlines_list:
        return pd.DataFrame()

    import torch

    with _model_load_lock:
        tokenizer, model = _load_finbert()

    df = pd.DataFrame(headlines_list)
    headlines = df['Headline'].tolist()
    
    # Tokenize input text
    inputs = tokenizer(headlines, padding=True, truncation=True, return_tensors="pt")
    
    # Run predictions without calculating gradients (faster)
    with torch.no_grad():
        outputs = model(**inputs)
        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
    
    # FinBERT labels: 0 -> Positive, 1 -> Negative, 2 -> Neutral
    df['Positive %'] = predictions[:, 0].numpy() * 100
    df['Negative %'] = predictions[:, 1].numpy() * 100
    df['Neutral %'] = predictions[:, 2].numpy() * 100
    
    # Assign the dominant sentiment label
    labels = ['Positive', 'Negative', 'Neutral']
    dominant_idx = torch.argmax(predictions, dim=-1).numpy()
    df['Sentiment'] = [labels[idx] for idx in dominant_idx]
    
    return df
