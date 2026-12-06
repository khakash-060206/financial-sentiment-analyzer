import logging
from pathlib import Path

import streamlit as st

from analyzer import NewsFeedError, analyze_sentiment, fetch_financial_news
from brief import SENTIMENTS, render_headlines, render_sentiment_summary


st.set_page_config(page_title="Financial News Sentiment Analyzer", layout="wide")
styles = Path(__file__).with_name("brief.css").read_text(encoding="utf-8")
st.markdown(f"<style>{styles}</style>", unsafe_allow_html=True)
st.title("Financial News Sentiment Analyzer")
st.caption("Read how FinBERT scores up to 10 recent Yahoo Finance headlines for a ticker.")

with st.form("ticker_lookup", border=False):
    input_column, button_column = st.columns([3, 2])
    with input_column:
        ticker = st.text_input("Ticker symbol", value="DB", placeholder="e.g. AAPL").strip().upper()
    with button_column:
        submitted = st.form_submit_button("Analyze headlines", type="primary", use_container_width=True)

if not submitted:
    st.stop()

if not ticker:
    st.warning("Enter a ticker symbol to analyze its headlines.")
    st.stop()

with st.spinner(f"Analyzing headlines for {ticker}…"):
    try:
        raw_news = fetch_financial_news(ticker)
        if not raw_news:
            st.warning(f"No usable headlines found for {ticker}. Check the ticker or try again later.")
            st.stop()
        results = analyze_sentiment(raw_news)
    except NewsFeedError:
        logging.getLogger(__name__).exception("Yahoo Finance feed request failed")
        st.error("The Yahoo Finance news feed is unavailable. Try again later.")
        st.stop()
    except OSError:
        logging.getLogger(__name__).exception("FinBERT analysis failed")
        st.error("FinBERT could not analyze the headlines. Check access to the model files and try again.")
        st.stop()

averages = {label: results[f"{label} %"].mean() for label in SENTIMENTS}
st.markdown(render_sentiment_summary(ticker, len(results), averages), unsafe_allow_html=True)
if averages["Negative"] > 40:
    st.warning("The average negative headline score exceeded 40% before rounding.")

st.subheader("Headline scores")
with st.expander("Compare scores in a table"):
    score_columns = [f"{label} %" for label in SENTIMENTS]
    table = results[["Headline", "Published", "Sentiment", *score_columns]]
    st.dataframe(
        table.style.format({column: "{:.1f}%" for column in score_columns}),
        use_container_width=True,
        hide_index=True,
    )
st.markdown(render_headlines(results.to_dict("records")), unsafe_allow_html=True)
