import unittest

from brief import render_headlines, render_sentiment_summary


class BriefTests(unittest.TestCase):
    def test_summary_labels_each_average_and_names_the_ticker(self):
        summary = render_sentiment_summary("DB", 2, {"Positive": 25.0, "Neutral": 35.0, "Negative": 40.0})

        self.assertIn("DB sentiment brief", summary)
        self.assertIn("2 headlines from Yahoo Finance", summary)
        for label, score in (("Positive", "25.0%"), ("Neutral", "35.0%"), ("Negative", "40.0%")):
            self.assertIn(f"{label}</dt><dd>{score}", summary)

    def test_headline_escapes_feed_text_and_only_links_to_web_urls(self):
        item = {
            "Headline": "<img src=x> & Markets",
            "Published": "Fri, 04 Dec 2026 12:30:56 +0000",
            "Link": 'https://example.test/news?one=1&two="2"',
            "Sentiment": "Neutral",
            "Positive %": 20.0,
            "Neutral %": 50.0,
            "Negative %": 30.0,
        }

        result = render_headlines([item])

        self.assertNotIn("<img", result)
        self.assertIn("&lt;img src=x&gt; &amp; Markets", result)
        self.assertIn('href="https://example.test/news?one=1&amp;two=&quot;2&quot;"', result)
        self.assertIn("04 Dec 2026", result)
        for link in ("javascript:alert(1)", "//example.test/", "https://[invalid", ""):
            with self.subTest(link=link):
                self.assertNotIn("href=", render_headlines([{**item, "Link": link}]))

        invalid_date = "Fri, 5 Jun 2026 12:00:00 +999999999999999999999"
        self.assertIn(invalid_date, render_headlines([{**item, "Published": invalid_date}]))
