import logging
from pathlib import Path

import streamlit as st

from analyzer import NewsFeedError, analyze_sentiment, fetch_financial_news
from brief import render_headlines, render_sentiment_summary
from reporting import (
    MAX_PORTFOLIO_TICKERS,
    RECENCY_HALF_LIFE_HOURS,
    SENTIMENTS,
    calculate_averages,
    parse_portfolio_csv,
)


def load_ticker(ticker):
    try:
        headlines = fetch_financial_news(ticker)
    except NewsFeedError:
        logging.getLogger(__name__).exception("Yahoo Finance feed request failed for %s", ticker)
        return None, "Feed unavailable"

    if not headlines:
        return None, "No usable headlines"

    try:
        return analyze_sentiment(headlines), "Analyzed"
    except OSError:
        logging.getLogger(__name__).exception("FinBERT analysis failed for %s", ticker)
        return None, "Model unavailable"


st.set_page_config(page_title="Financial News Sentiment Analyzer", layout="wide")
styles = Path(__file__).with_name("brief.css").read_text(encoding="utf-8")
st.markdown(f"<style>{styles}</style>", unsafe_allow_html=True)
st.title("Financial News Sentiment Analyzer")
st.caption("FinBERT scores up to 10 recent Yahoo Finance headlines per ticker.")

mode = st.radio("Analysis mode", ("Single ticker", "Portfolio CSV"), horizontal=True)
is_portfolio = mode == "Portfolio CSV"
with st.form("ticker_lookup", border=False):
    input_column, button_column = st.columns([3, 2])
    with input_column:
        if is_portfolio:
            uploaded = st.file_uploader(
                "Portfolio CSV file",
                type=["csv"],
                help=f"Include a ticker column with up to {MAX_PORTFOLIO_TICKERS} distinct symbols.",
            )
        else:
            ticker = st.selectbox("Ticker symbol", ("DB", "AAPL", "MSFT", "TSLA"))
    with button_column:
        submitted = st.form_submit_button("Analyze headlines", type="primary", use_container_width=True)
    time_weighted = st.checkbox(
        "Weight recent headlines more heavily",
        help=f"A headline {RECENCY_HALF_LIFE_HOURS} hours older gets half as much weight.",
    )

if not submitted:
    st.stop()

if is_portfolio:
    if uploaded is None:
        st.warning("Choose a portfolio CSV file to analyze.")
        st.stop()
    try:
        tickers = parse_portfolio_csv(uploaded.getvalue())
    except ValueError as error:
        st.error(str(error))
        st.stop()
else:
    tickers = [ticker]

reports = {}
portfolio_rows = []
with st.spinner("Analyzing portfolio headlines…" if is_portfolio else f"Analyzing headlines for {ticker}…"):
    for symbol in tickers:
        results, status = load_ticker(symbol)
        if results is None:
            if not is_portfolio:
                if status == "No usable headlines":
                    st.warning(f"No usable headlines found for {symbol}. Check back later.")
                else:
                    st.error(f"{status} for {symbol}. Try again later.")
                st.stop()

            portfolio_rows.append({
                "Ticker": symbol, "Headlines": 0, **dict.fromkeys(SENTIMENTS), "Status": status,
            })
            continue

        headlines = results.to_dict("records")
        averages = calculate_averages(headlines, time_weighted=time_weighted)
        reports[symbol] = (headlines, averages)
        if is_portfolio:
            portfolio_rows.append({
                "Ticker": symbol,
                "Headlines": len(headlines),
                **averages,
                "Status": "Negative score above 40%" if averages["Negative"] > 40 else status,
            })

if time_weighted:
    st.caption(f"Time-weighted averages · {RECENCY_HALF_LIFE_HOURS}-hour half-life")

if is_portfolio:
    st.subheader("Portfolio summary")
    st.dataframe(
        portfolio_rows,
        column_config={label: st.column_config.NumberColumn(format="%.1f%%") for label in SENTIMENTS},
        hide_index=True,
        use_container_width=True,
    )
    for symbol, (headlines, _) in reports.items():
        with st.expander(f"Headlines for {symbol}"):
            st.markdown(render_headlines(headlines), unsafe_allow_html=True)
    st.stop()

headlines, averages = reports[ticker]
st.markdown(render_sentiment_summary(ticker, len(headlines), averages), unsafe_allow_html=True)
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
st.markdown(render_headlines(headlines), unsafe_allow_html=True)
