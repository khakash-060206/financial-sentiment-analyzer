# Financial News Sentiment Analyzer

A Streamlit dashboard that uses FinBERT to score recent Yahoo Finance headlines for a ticker or a portfolio.

## Run locally

Use Python 3.11 with the pinned versions in [requirements.txt](requirements.txt). Internet access is required to fetch headlines and download the FinBERT model on the first analysis if its files are missing from the local cache.

```sh
git clone https://github.com/khakash-060206/financial-sentiment-analyzer.git
cd financial-sentiment-analyzer
```

If you opened this README on a feature branch, switch to that branch after cloning.

### Windows x64 with PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Linux and Apple silicon Macs

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501).

To switch between light and dark mode, open the app menu (⋮) in the upper-right corner, choose **Settings**, and select **Light** or **Dark** under **Appearance**.

## Analyze headlines

### Single ticker

Select **Single ticker**, pick `DB`, `AAPL`, `MSFT`, or `TSLA`, and click **Analyze headlines**. The sentiment brief shows the average scores and links to the original articles when available. Open **Compare scores in a table** to sort the individual scores.

### Portfolio CSV

Select **Portfolio CSV**, upload a UTF-8 CSV, and click **Analyze headlines**. Put one symbol per row under a `ticker` column.

```csv
ticker
AAPL
MSFT
TSLA
```

The file can be up to 64 KiB and contain up to 10 distinct tickers. The app trims surrounding spaces, uppercases symbols, keeps the first occurrence of each symbol, and ignores extra columns.

The report shows one row per ticker with its headline count, average scores, and status. If a ticker's feed is unavailable or has no usable headlines, its status explains what happened and the other results still appear. Open a successful ticker's details to read the headlines and follow their source links.

## How the scores work

The app reads up to 10 usable Yahoo Finance RSS headlines per ticker. FinBERT assigns positive, neutral, and negative scores to each headline. The highest score sets its sentiment label.

Each headline contributes equally to the averages by default. Enable **Weight recent headlines more heavily** in either mode to halve a headline's weight for every 48 hours between its publication and the newest usable publication date for that ticker. Headlines with an unusable date receive the weight of the oldest usable date. When every date is unusable, all headlines receive equal weight.

The report flags a ticker when its average negative score exceeds 40% before rounding.

## Tests

Run the suite from the project directory.

```sh
python -m unittest discover -s tests -v
```

## Roadmap

- Add more news sources.
- Save past reports and chart sentiment over time.
- Notify subscribers when the negative score crosses the threshold.
- Explore fine-tuning FinBERT on bank-internal risk reports.

## License

This project is licensed under the MIT License.
