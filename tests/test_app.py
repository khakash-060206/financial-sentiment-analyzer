import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import analyzer


class DashboardTests(unittest.TestCase):
    def test_warns_only_when_negative_headline_score_exceeds_threshold(self):
        app = Path(__file__).resolve().parents[1] / "app.py"
        for negative_score, expects_warning in ((39.99, False), (40.0, False), (40.01, True)):
            with self.subTest(negative_score=negative_score):
                streamlit = MagicMock()
                streamlit.selectbox.return_value = "AAPL"
                streamlit.form_submit_button.return_value = True
                streamlit.columns.return_value = [MagicMock(), MagicMock()]

                scores = MagicMock()
                series = {
                    "Negative %": Mock(mean=Mock(return_value=negative_score)),
                    "Positive %": Mock(mean=Mock(return_value=20.0)),
                    "Neutral %": Mock(mean=Mock(return_value=80.0 - negative_score)),
                }
                table = MagicMock()
                scores.__getitem__.side_effect = lambda key: series[key] if isinstance(key, str) else table
                scores.__len__.return_value = 1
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
