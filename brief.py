from email.utils import parsedate_to_datetime
from html import escape
from urllib.parse import urlsplit


SENTIMENTS = ("Positive", "Neutral", "Negative")


def render_sentiment_summary(ticker, headline_count, averages):
    metrics = []
    segments = []
    for label in SENTIMENTS:
        score = averages[label]
        tone = label.lower()
        metrics.append(f'<div class="{tone}"><dt>{label}</dt><dd>{score:.1f}%</dd></div>')
        segments.append(f'<span class="{tone}" style="flex-grow:{score:f}"></span>')

    unit = "headline" if headline_count == 1 else "headlines"
    return (
        '<section class="brief-summary" aria-labelledby="brief-title">'
        f'<h2 id="brief-title">{escape(ticker)} sentiment brief</h2>'
        f'<p>{headline_count} {unit} from Yahoo Finance</p>'
        f'<div class="brief-bar" aria-hidden="true">{"".join(segments)}</div>'
        f'<dl class="brief-averages" aria-label="Average FinBERT scores">{"".join(metrics)}</dl>'
        '</section>'
    )


def render_headlines(records):
    items = []
    for item in records:
        headline = escape(item["Headline"])
        link = item["Link"]
        try:
            url = urlsplit(link)
            if url.scheme in ("https", "http") and url.hostname:
                headline = f'<a href="{escape(link)}" target="_blank" rel="noopener noreferrer">{headline}</a>'
        except ValueError:
            pass

        date = item["Published"]
        if date:
            try:
                published = parsedate_to_datetime(date)
                date = f'<time datetime="{published.isoformat()}">{published:%d %b %Y}</time>'
            except ValueError:
                date = escape(date)

        sentiment = item["Sentiment"]
        scores = "".join(
            f'<div><dt>{label}</dt><dd>{item[f"{label} %"]:.1f}%</dd></div>'
            for label in SENTIMENTS
        )
        items.append(
            '<li class="brief-headline">'
            f'<div><h3>{headline}</h3><p>{date}{" · " if date else ""}{escape(sentiment)}</p></div>'
            f'<dl aria-label="FinBERT scores">{scores}</dl>'
            '</li>'
        )

    return f'<ul class="brief-headlines" aria-label="Headline scores" role="list">{"".join(items)}</ul>'
