import unittest

from reporting import calculate_averages, parse_portfolio_csv


class PortfolioCSVTests(unittest.TestCase):
    def test_reads_ticker_column_and_keeps_first_occurrence(self):
        data = (
            '\ufeffname, TiCkEr ,notes\r\n'
            'Apple, aapl ,"Portfolio, core"\r\n'
            'Market,^gspc,\r\n'
            'Berkshire,BRK-B,\r\n'
            'Duplicate,AAPL,\r\n'
            'Blank, ,\r\n'
            '\r\n'
            'Futures,es=f,\r\n'
        ).encode('utf-8')

        self.assertEqual(parse_portfolio_csv(data), ['AAPL', '^GSPC', 'BRK-B', 'ES=F'])

    def test_rejects_invalid_csv(self):
        samples = (
            (b'ticker\n\xff', 'UTF-8'),
            (b'symbol\nAAPL', 'ticker column'),
            (b'ticker, TICKER\nAAPL,MSFT', 'ticker column'),
            (b'ticker\n"AAPL', 'invalid CSV'),
            (b'ticker,note\nAAPL', 'row 2'),
            (b'ticker\nAAPL,MSFT', 'row 2'),
            (b'ticker\nAAPL&MSFT', 'ticker on row 2'),
            ('ticker\nß'.encode('utf-8'), 'ticker on row 2'),
            (b'ticker\n^^', 'ticker on row 2'),
            (b'ticker\n' + b'A' * 33, 'ticker on row 2'),
            (b'ticker\n \n', 'at least one ticker'),
        )
        for data, message in samples:
            with self.subTest(data=data):
                with self.assertRaisesRegex(ValueError, message):
                    parse_portfolio_csv(data)

    def test_limits_upload_size_and_distinct_tickers(self):
        exactly_ten = b'ticker\n' + '\n'.join(f'T{i}' for i in range(10)).encode('ascii')
        self.assertEqual(len(parse_portfolio_csv(exactly_ten + b'\nT3')), 10)

        with self.assertRaisesRegex(ValueError, 'up to 10 distinct tickers'):
            parse_portfolio_csv(exactly_ten + b'\nEXTRA')
        with self.assertRaisesRegex(ValueError, '64 KiB'):
            parse_portfolio_csv(b'ticker\n' + b' ' * (64 * 1024))


class SentimentAverageTests(unittest.TestCase):
    def test_time_weighting_halves_weight_after_48_hours(self):
        rows = [
            {'Published': 'Sat, 1 Feb 2025 13:00:00 +0100', 'Positive %': 0, 'Neutral %': 10, 'Negative %': 90},
            {'Published': 'Mon, 3 Feb 2025 12:00:00 +0000', 'Positive %': 60, 'Neutral %': 10, 'Negative %': 30},
        ]

        self.assertEqual(calculate_averages(rows), {'Positive': 30, 'Neutral': 10, 'Negative': 60})
        self.assertEqual(calculate_averages(rows, time_weighted=True), {'Positive': 40, 'Neutral': 10, 'Negative': 50})

    def test_unusable_dates_receive_oldest_dated_rows_weight(self):
        dated_rows = [
            {'Published': 'Mon, 3 Feb 2025 12:00:00 +0000', 'Positive %': 80, 'Neutral %': 10, 'Negative %': 10},
            {'Published': 'Sat, 1 Feb 2025 12:00:00 +0000', 'Positive %': 0, 'Neutral %': 10, 'Negative %': 90},
        ]

        for value in ('not a date', 'Fri, 5 Jun 2026 12:00:00 +999999999999999999999'):
            with self.subTest(value=value):
                rows = dated_rows + [{'Published': value, 'Positive %': 0, 'Neutral %': 10, 'Negative %': 90}]
                self.assertEqual(calculate_averages(rows, time_weighted=True), {'Positive': 40, 'Neutral': 10, 'Negative': 50})

    def test_uses_equal_weights_when_no_dates_are_usable(self):
        rows = [
            {'Published': 'Mon, 3 Feb 2025 12:00:00 -0000', 'Positive %': 10, 'Neutral %': 0, 'Negative %': 90},
            {'Published': '', 'Positive %': 90, 'Neutral %': 0, 'Negative %': 10},
        ]

        self.assertEqual(calculate_averages(rows, time_weighted=True), {'Positive': 50, 'Neutral': 0, 'Negative': 50})
