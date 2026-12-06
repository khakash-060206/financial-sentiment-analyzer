import logging

import streamlit as st
from analyzer import NewsFeedError, analyze_sentiment, fetch_financial_news

st.set_page_config(page_title="Financial News Sentiment Analyzer", page_icon="📈", layout="wide")

st.title("Financial News Sentiment Analyzer")
st.markdown("FinBERT scores recent Yahoo Finance headlines as positive, negative, or neutral.")

# Sidebar for inputs
st.sidebar.header("Configuration")
ticker = st.sidebar.text_input("Enter Stock Ticker (e.g., DB, AAPL, MSFT, TSLA):", value="DB").upper().strip()

analyze_btn = st.sidebar.button("Analyze headlines")

if analyze_btn:
    if not ticker:
        st.warning("Please enter a valid ticker symbol.")
    else:
        with st.spinner(f"Analyzing headlines for {ticker}..."):
            results_df = None
            try:
                raw_news = fetch_financial_news(ticker)
                if raw_news:
                    results_df = analyze_sentiment(raw_news)
                else:
                    st.warning(f"No usable headlines found for {ticker}. Check the ticker or try again later.")
            except NewsFeedError:
                logging.getLogger(__name__).exception("Yahoo Finance feed request failed")
                st.error("The Yahoo Finance news feed is unavailable. Try again later.")
            except OSError:
                logging.getLogger(__name__).exception("FinBERT analysis failed")
                st.error("FinBERT could not analyze the headlines. Check access to the model files and try again.")

            if results_df is not None:
                avg_neg = results_df['Negative %'].mean()
                avg_pos = results_df['Positive %'].mean()

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(label="Average negative score", value=f"{avg_neg:.1f}%")
                with col2:
                    st.metric(label="Average positive score", value=f"{avg_pos:.1f}%")
                with col3:
                    st.metric(label="Headlines analyzed", value=len(results_df))

                if avg_neg > 40:
                    st.warning("The average negative headline score exceeded 40% before rounding.")

                st.subheader(f"Headline scores for {ticker}")
                
                # Stylized dataframe for presentation
                def color_sentiment(val):
                    if val == 'Positive':
                        color = '#d4edda' # Light green
                    elif val == 'Negative':
                        color = '#f8d7da' # Light red
                    else:
                        color = '#f1f3f5' # Light gray
                    return f'background-color: {color}'
                
                styled_df = results_df[['Published', 'Headline', 'Sentiment', 'Positive %', 'Negative %', 'Neutral %']].style.applymap(
                    color_sentiment, subset=['Sentiment']
                ).format({
                    'Positive %': '{:.1f}%',
                    'Negative %': '{:.1f}%',
                    'Neutral %': '{:.1f}%'
                })
                
                st.dataframe(styled_df, use_container_width=True)
