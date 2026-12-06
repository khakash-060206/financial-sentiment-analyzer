# Financial News Sentiment Analyzer

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Streamlit App](https://img.shields.io/badge/Streamlit-1.35.0-red.svg)](https://streamlit.io/)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Transformers-4.41.2-yellow.svg)](https://huggingface.co/transformers/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.3.1-orange.svg)](https://pytorch.org/)

This dashboard uses FinBERT to score the sentiment of recent Yahoo Finance headlines for a ticker.

---

## 📖 Table of Contents
- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [Architecture & Workflow](#-architecture--workflow)
- [Tech Stack](#-tech-stack)
- [Installation & Setup](#-installation--setup)
- [Usage Guide](#-usage-guide)
- [Regression Tests](#regression-tests)
- [Project Structure](#-project-structure)
- [Future Innovations](#-future-innovations)
- [License](#-license)

---

## 🔍 Project Overview

FinBERT assigns positive, negative, and neutral scores to each headline. The highest score gives the headline’s sentiment label. The dashboard summarizes the headlines in the current report.

---

## 🌟 Key Features

- Fetches up to 10 headlines for the requested ticker from Yahoo Finance RSS in feed order. The request uses a 10-second socket timeout.
- Uses `ProsusAI/finbert` for headline sentiment classification.
- Shows a warning when the arithmetic mean of unrounded negative scores exceeds 40%.

---

## ⚙️ Architecture & Workflow

```mermaid
graph TD
    A[User Inputs Ticker] --> B[Yahoo Finance RSS Feed]
    B -->|Fetch XML| C[XML Parsing]
    C -->|Extract up to 10 headlines| D[Tokenization via FinBERT Tokenizer]
    D -->|Tensors| E[FinBERT Model Classification]
    E -->|Logits| F[Softmax Probability Mapping]
    F -->|Scores| G[Average Sentiment Scores and Headline Count]
    G --> H[Streamlit Dashboard Rendering]
    G -->|Negative average above 40%| I[Dashboard Warning]
```

1. The feed parser skips items with missing or blank headlines. Publication dates and links can be blank.
2. The first assessment with usable headlines loads the FinBERT tokenizer and model, downloading the files if needed. Later assessments reuse them while the app process is running.
3. Softmax converts model logits to sentiment scores, which are expressed as percentages.
4. Streamlit displays the headline scores and the report summary.

---

## 🛠️ Tech Stack

| Technology | Library | Version | Description |
| :--- | :--- | :--- |
| **Python** | 3.8+ | Core application logic |
| **Streamlit** | 1.35.0 | User interface & reactive rendering |
| **Hugging Face Transformers** | 4.41.2 | Deep learning model pipeline loading |
| **PyTorch** | 2.3.1 | Tensor operations and neural network inference |
| **Pandas** | 2.2.2 | Data structuring, metric aggregation, and styling |
| **NLTK** | 3.8.1 | Text parsing helper libraries |
| **Urllib3** | 2.2.1 | Secure HTTP requests to Yahoo Finance RSS |

---

## 🚀 Installation & Setup

Follow these steps to run the financial sentiment analyzer locally:

### Prerequisites
- Python 3.8 to 3.11 installed.
- Internet access to fetch Yahoo Finance news and download FinBERT files if they are missing from the local cache.

### Steps

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/financial-sentiment-analyzer.git
   cd financial-sentiment-analyzer
   ```

2. **Create a Virtual Environment** (Recommended)
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   > ⚠️ **Note**: Installing `torch` (PyTorch) and `transformers` may take a few minutes depending on your internet connection.

4. **Launch the Application**
   ```bash
   streamlit run app.py
   ```

5. **Access the Dashboard**
   Open your browser and navigate to:
   ```text
   http://localhost:8501
   ```

---

## 📈 Usage Guide

1. Enter a ticker symbol in the sidebar, such as `DB`, `AAPL`, or `TSLA`.
2. Click **Analyze headlines**.
3. Review **Average negative score**, **Average positive score**, and **Headlines analyzed**. The table shows each headline, its publication date when available, and its sentiment scores. The table marks negative headlines in light red and positive headlines in light green.

When Yahoo Finance is unavailable or returns a feed the app cannot read, the dashboard shows a feed error. A readable feed with no usable headlines gets its own message.

---

## Regression Tests

Run the regression tests from the project directory.

```bash
python -m unittest discover -s tests -v
```

---

## 📁 Project Structure

```text
financial-sentiment-analyzer/
├── __pycache__/            # Python bytecode cache
├── analyzer.py             # Logic for fetching RSS feed and running FinBERT inference
├── app.py                  # Streamlit frontend layout and interactive tables
├── requirements.txt        # Project dependencies and version pins
└── README.md               # Documentation (this file)
```

- **[analyzer.py](file:///c:/College_Stuff/financial-sentiment-analyzer/analyzer.py)**: Handles network requests to Yahoo Finance RSS and utilizes PyTorch + Hugging Face's pipeline to produce sentiment scores.
- **[app.py](file:///c:/College_Stuff/financial-sentiment-analyzer/app.py)**: Configures the layout, manages state, computes aggregate sentiment variables, and styles the user dashboard.

---

## 🔮 Future Innovations & Roadmap

To evolve this tool into an enterprise-grade risk management platform, the following features are proposed:

- [ ] **Multi-Source Scraping**: Expand scraping capabilities to ingest news from Bloomberg, Reuters, Wall Street Journal, and social sentiment indicators (e.g., Stocktwits, Reddit).
- [ ] **Historical Trend Analytics**: Save analysis reports to a database to plot historical sentiment changes over weeks or months.
- [ ] **Time-Weighted Sentiment**. Weight newer headlines more heavily when computing average sentiment scores.
- [ ] **Automated Alerts**. Notify subscribers when a ticker’s average negative score exceeds the dashboard threshold.
- [ ] **Portfolio Batch Processing**: Enable CSV file uploads of custom stock portfolios to analyze multiple assets simultaneously on a single grid dashboard.
- [ ] **Proprietary Model Fine-Tuning**: Fine-tune FinBERT on bank-internal risk reports to better match organizational definitions of credit and market hazards.

---

## 📄 License

This project is licensed under the MIT License. 
