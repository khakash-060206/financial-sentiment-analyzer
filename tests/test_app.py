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
                streamlit.sidebar.text_input.return_value = "DB"
                streamlit.sidebar.button.return_value = True
                streamlit.columns.return_value = [MagicMock(), MagicMock(), MagicMock()]

                scores = MagicMock()
                negative = MagicMock()
                negative.mean.return_value = negative_score
                positive = MagicMock()
                positive.mean.return_value = 20.0
                table = MagicMock()
                columns = {"Negative %": negative, "Positive %": positive}
                scores.__getitem__.side_effect = lambda key: columns[key] if isinstance(key, str) else table
                scores.__len__.return_value = 2

                with patch.dict(sys.modules, {"streamlit": streamlit}), patch.multiple(
                    analyzer,
                    fetch_financial_news=Mock(return_value=[{"Headline": "Example"}]),
                    analyze_sentiment=Mock(return_value=scores),
                ):
                    runpy.run_path(str(app), run_name="__main__")

                if expects_warning:
                    streamlit.warning.assert_called_once()
                    self.assertIn("40%", streamlit.warning.call_args.args[0])
                else:
                    streamlit.warning.assert_not_called()
                streamlit.error.assert_not_called()
                streamlit.metric.assert_any_call(label="Average negative score", value=f"{negative_score:.1f}%")
                streamlit.metric.assert_any_call(label="Headlines analyzed", value=2)
                streamlit.dataframe.assert_called_once()
