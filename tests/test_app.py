import runpy
import sys
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import analyzer


class DashboardTests(unittest.TestCase):
    def test_warns_only_when_negative_headline_score_exceeds_threshold(self):
        app = Path(__file__).resolve().parents[1] / "app.py"
        for negative_score, expects_warning in ((39.99, False), (40.0, False), (40.01, True)):
            with self.subTest(negative_score=negative_score):
                streamlit = MagicMock()
                streamlit.radio.return_value = "Single ticker"
                streamlit.checkbox.return_value = False
                streamlit.selectbox.return_value = "AAPL"
                streamlit.form_submit_button.return_value = True
                streamlit.columns.return_value = [MagicMock(), MagicMock()]

                scores = MagicMock()
                scores.to_dict.return_value = [{
                    "Headline": "Example headline",
                    "Link": "https://example.test/news",
                    "Published": "",
                    "Sentiment": "Negative",
                    "Positive %": 20.0,
                    "Neutral %": 80.0 - negative_score,
                    "Negative %": negative_score,
                }]

                fetch_news = Mock(return_value=[{"Headline": "Example"}])
                with patch.dict(sys.modules, {"streamlit": streamlit}), patch.multiple(
                    analyzer,
                    fetch_financial_news=fetch_news,
                    analyze_sentiment=Mock(return_value=scores),
                ):
                    runpy.run_path(str(app), run_name="__main__")

                if expects_warning:
                    streamlit.warning.assert_called_once()
                    self.assertIn("40%", streamlit.warning.call_args.args[0])
                else:
                    streamlit.warning.assert_not_called()
                streamlit.error.assert_not_called()
                streamlit.selectbox.assert_called_once_with("Ticker symbol", ("DB", "AAPL", "MSFT", "TSLA"))
                fetch_news.assert_called_once_with("AAPL")
                summary, headlines = [call.args[0] for call in streamlit.markdown.call_args_list[1:]]
                self.assertIn("AAPL sentiment brief", summary)
                self.assertIn(f"Negative</dt><dd>{negative_score:.1f}%", summary)
                self.assertIn("1 headline from Yahoo Finance", summary)
                self.assertIn("Example headline</a>", headlines)
                streamlit.dataframe.assert_called_once()

    def test_portfolio_keeps_good_results_when_another_feed_fails(self):
        app = Path(__file__).resolve().parents[1] / "app.py"
        streamlit = MagicMock()
        streamlit.radio.return_value = "Portfolio CSV"
        streamlit.checkbox.return_value = False
        streamlit.columns.return_value = [MagicMock(), MagicMock()]
        streamlit.file_uploader.return_value = BytesIO(b"ticker\nDB\nAAPL\n")
        streamlit.form_submit_button.return_value = True
        streamlit.stop.side_effect = SystemExit

        records = [{
            "Headline": "Example headline",
            "Link": "https://example.test/news",
            "Published": "",
            "Sentiment": "Positive",
            "Positive %": 55.0,
            "Neutral %": 25.0,
            "Negative %": 20.0,
        }]
        scores = Mock(to_dict=Mock(return_value=records))
        fetch_news = Mock(side_effect=[analyzer.NewsFeedError("offline"), records])
        with patch.dict(sys.modules, {"streamlit": streamlit}), patch.multiple(
            analyzer,
            fetch_financial_news=fetch_news,
            analyze_sentiment=Mock(return_value=scores),
        ), self.assertLogs(level="ERROR"), self.assertRaises(SystemExit):
            runpy.run_path(str(app), run_name="__main__")

        table = streamlit.dataframe.call_args.args[0]
        self.assertEqual([(row["Ticker"], row["Status"]) for row in table], [
            ("DB", "Feed unavailable"), ("AAPL", "Analyzed"),
        ])
        self.assertEqual(table[1]["Positive"], 55.0)
        self.assertIsNone(table[0]["Positive"])
