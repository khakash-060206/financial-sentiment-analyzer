from __future__ import annotations

import csv
import re
from datetime import datetime
from email.utils import parsedate_to_datetime
from io import StringIO
from math import fsum


SENTIMENTS = ('Positive', 'Neutral', 'Negative')
MAX_PORTFOLIO_TICKERS = 10
RECENCY_HALF_LIFE_HOURS = 48
_MAX_CSV_BYTES = 64 * 1024
_TICKER_PATTERN = re.compile(r'(?=.*[A-Z0-9])[A-Z0-9.^=_-]{1,32}', re.IGNORECASE | re.ASCII)


def parse_portfolio_csv(data: bytes) -> list[str]:
    """Read unique ticker symbols in upload order."""
    if len(data) > _MAX_CSV_BYTES:
        raise ValueError('Upload a CSV file no larger than 64 KiB.')
    try:
        decoded = data.decode('utf-8-sig')
    except UnicodeDecodeError as error:
        raise ValueError('Save the portfolio CSV as UTF-8 and try again.') from error

    reader = csv.reader(StringIO(decoded, newline=''), strict=True)
    tickers = {}
    try:
        header = [cell.strip().lower() for cell in next(reader, [])]
        if header.count('ticker') != 1:
            raise ValueError('Include exactly one ticker column in the CSV header.')
        ticker_column = header.index('ticker')

        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError(f'Check row {reader.line_num} for missing or extra cells.')
            ticker = row[ticker_column].strip()
            if not ticker:
                continue
            if not _TICKER_PATTERN.fullmatch(ticker):
                raise ValueError(f'Check the ticker on row {reader.line_num}.')
            tickers[ticker.upper()] = None
            if len(tickers) > MAX_PORTFOLIO_TICKERS:
                raise ValueError(f'Include up to {MAX_PORTFOLIO_TICKERS} distinct tickers.')
    except csv.Error as error:
        raise ValueError(f'The portfolio contains invalid CSV near row {reader.line_num}.') from error

    if not tickers:
        raise ValueError('Include at least one ticker in the CSV.')
    return list(tickers)


def _published_at(value: str) -> datetime | None:
    try:
        published = parsedate_to_datetime(value)
    except (ValueError, OverflowError):
        return None
    return published if published.tzinfo is not None else None


def calculate_averages(records: list[dict], *, time_weighted: bool = False) -> dict[str, float]:
    """Average the three FinBERT scores for a nonempty batch of headlines."""
    weights = [1.0] * len(records)
    if time_weighted:
        dates = [_published_at(record['Published']) for record in records]
        dated = [date for date in dates if date is not None]
        if dated:
            oldest, newest = min(dated), max(dated)
            half_life_seconds = RECENCY_HALF_LIFE_HOURS * 3600
            weights = [
                2 ** (-(newest - (date or oldest)).total_seconds() / half_life_seconds)
                for date in dates
            ]

    total_weight = fsum(weights)
    return {
        sentiment: fsum(record[f'{sentiment} %'] * weight for record, weight in zip(records, weights)) / total_weight
        for sentiment in SENTIMENTS
    }
