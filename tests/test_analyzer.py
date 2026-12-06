import io
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

import analyzer


class NewsFeedTests(unittest.TestCase):
    def test_skips_missing_and_blank_headlines_and_keeps_optional_metadata(self):
        feed = b"""<rss><channel>
          <item><link>https://example.test/no-title</link></item>
          <item><title>   </title></item>
          <item><title> First headline </title></item>
          <item><title>Second headline</title><pubDate>Today</pubDate>
            <link>https://example.test/second</link></item>
        </channel></rss>"""

        with patch("analyzer.urllib.request.urlopen", return_value=io.BytesIO(feed)):
            result = analyzer.fetch_financial_news("DB")

        self.assertEqual(result, [
            {"Headline": "First headline", "Published": "", "Link": ""},
            {"Headline": "Second headline", "Published": "Today", "Link": "https://example.test/second"},
        ])

    def test_encodes_ticker_and_sets_socket_timeout(self):
        with patch("analyzer.urllib.request.urlopen", return_value=io.BytesIO(b"<rss><channel/></rss>")) as open_url:
            analyzer.fetch_financial_news("^GSPC")

        request = open_url.call_args.args[0]
        self.assertEqual(parse_qs(urlsplit(request.full_url).query), {"s": ["^GSPC"]})
        self.assertEqual(urlsplit(request.full_url).query, "s=%5EGSPC")
        self.assertEqual(open_url.call_args.kwargs.get("timeout"), 10)

    def test_returns_first_ten_usable_headlines_in_feed_order(self):
        items = "<item/>" + "".join(f"<item><title>Headline {i}</title></item>" for i in range(12))
        feed = f"<rss><channel>{items}</channel></rss>".encode()

        with patch("analyzer.urllib.request.urlopen", return_value=io.BytesIO(feed)):
            result = analyzer.fetch_financial_news("DB")

        self.assertEqual([item["Headline"] for item in result], [f"Headline {i}" for i in range(10)])

    def test_raises_on_network_or_feed_failure(self):
        for response in (
            {"side_effect": URLError("offline")},
            {"side_effect": TimeoutError("timed out")},
            {"return_value": io.BytesIO(b"<rss>")},
            {"return_value": io.BytesIO(b"<html/>")},
            {"return_value": io.BytesIO(b'<?xml version="1.0" encoding="made-up"?><rss><channel/></rss>')},
            {"return_value": io.BytesIO(b'<?xml version="1.0" encoding="shift_jis"?><rss><channel/></rss>')},
        ):
            with self.subTest(response=response), patch("analyzer.urllib.request.urlopen", **response):
                with self.assertRaisesRegex(analyzer.NewsFeedError, "Unable to read the news feed"):
                    analyzer.fetch_financial_news("DB")

    def test_empty_feed_returns_no_headlines(self):
        with patch("analyzer.urllib.request.urlopen", return_value=io.BytesIO(b"<rss><channel/></rss>")):
            self.assertEqual(analyzer.fetch_financial_news("DB"), [])


class StartupTests(unittest.TestCase):
    def test_analyzer_imports_without_third_party_packages(self):
        result = subprocess.run(
            [sys.executable, "-S", "-B", "-c", "import analyzer"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
