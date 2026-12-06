# Financial News Sentiment Analyzer

A Streamlit dashboard that scores recent Yahoo Finance headlines with [FinBERT](https://huggingface.co/ProsusAI/finbert) and flags tickers whose news turns negative. Analyze one ticker, or upload a portfolio CSV with up to 10 symbols.

![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)
![Streamlit 1.35](https://img.shields.io/badge/streamlit-1.35-red.svg)
![FinBERT](https://img.shields.io/badge/model-ProsusAI%2Ffinbert-yellow.svg)

## Features

- Score up to 10 recent headlines for one ticker, with average positive, neutral and negative scores and a link to each article.
- Upload a portfolio CSV and get one row per ticker. A failed feed affects only its own row.
- Flag any ticker whose average negative score exceeds 40%.
- Optionally give newer headlines more weight, with a 48-hour half-life.
- Switch between light and dark themes from the app's Settings menu.

## Quick start

Requires Python 3.11 and internet access. On the first analysis, the app downloads the FinBERT model from Hugging Face if it is not already cached.

```sh
git clone https://github.com/khakash-060206/financial-sentiment-analyzer.git
cd financial-sentiment-analyzer
```

Windows (PowerShell):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Linux and macOS:

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Then open [localhost:8501](http://localhost:8501).

## Usage

### Single ticker

1. Select **Single ticker**.
2. Choose `DB`, `AAPL`, `MSFT` or `TSLA`.
3. Click **Analyze headlines**.

The brief shows the average scores and lists each headline with its own scores. Expand **Compare scores in a table** to sort the headlines by score.

### Portfolio CSV

1. Select **Portfolio CSV**.
2. Upload a UTF-8 CSV file that has a `ticker` column.
3. Click **Analyze headlines**.

```csv
ticker
AAPL
MSFT
TSLA
```

| Rule | Limit |
|---|---|
| File size | 64 KiB |
| Distinct tickers | 10 |
| Header | exactly one `ticker` column; other columns are ignored |
| Symbols | trimmed and uppercased; duplicates keep their first position |

Each ticker's row shows its headline count, average scores and one of these statuses:

| Status | Meaning |
|---|---|
| Analyzed | Headlines were scored |
| Negative score above 40% | Headlines were scored and the risk flag is raised |
| Feed unavailable | Yahoo Finance returned an error or an unreadable feed |
| No usable headlines | The feed contained no headlines with a title |
| Model unavailable | FinBERT could not be loaded |

Below the table, expand an analyzed ticker to read its headlines and open the source articles.

### Theme

Open the app menu (⋮) in the upper-right corner, choose **Settings**, and select **Light** or **Dark** under **Appearance**.

## How scoring works

```mermaid
flowchart LR
    A[Yahoo Finance RSS] --> B[Up to 10 headlines]
    B --> C[FinBERT]
    C --> D[Per-headline scores]
    D --> E[Weighted averages]
    E --> F[Brief or portfolio report]
```

1. The app reads the Yahoo Finance RSS feed for each ticker and keeps the first 10 items that have a title.
2. FinBERT gives each headline a positive, neutral and negative probability. The highest of the three sets the headline's label.
3. By default every headline counts equally in the averages.
4. With **Weight recent headlines more heavily** enabled, a headline's weight halves for every 48 hours between its publication and the ticker's newest headline. Headlines without a readable date get the weight of the oldest dated headline. If no headline has a readable date, all headlines count equally.
5. The risk flag uses the unrounded average negative score.

## Project structure

| Path | Role |
|---|---|
| `app.py` | Streamlit page: input form, analysis loop, report layout |
| `analyzer.py` | RSS fetching and FinBERT inference |
| `reporting.py` | Portfolio CSV parsing and score averaging |
| `brief.py` | HTML for the sentiment brief and headline list |
| `brief.css` | Report styles for light and dark themes |
| `.streamlit/config.toml` | Default theme colors |
| `tests/` | Unit tests |

## Tests

```sh
python -m unittest discover -s tests -v
```

The tests mock the network and the model, so they run offline.

## Roadmap

- Add more news sources.
- Save past reports and chart sentiment over time.
- Notify subscribers when the negative score crosses the threshold.
- Explore fine-tuning FinBERT on bank-internal risk reports.

## Disclaimer

Scores describe the tone of news headlines. They are not investment advice.

## License

This project is licensed under the MIT License.
