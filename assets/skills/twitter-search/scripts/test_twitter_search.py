import os
import sys
import unittest
from unittest.mock import Mock, patch

import twitter_search as search


@patch.dict(os.environ, {"BLIPBIRD_API_KEY": "new", "TWITTER_API_KEY": "old"}, clear=True)
@patch("twitter_search.requests.get")
class SearchTest(unittest.TestCase):
    def test_repeated_cursor(self, get):
        get.side_effect = [
            Mock(status_code=200, json=Mock(return_value={
                "data": {"tweets": [{"id": i}]}, "next_cursor": "next", "has_next_page": True
            })) for i in ("1", "2")
        ]
        rows = search.fetch_all_tweets("new", "x", blipbird=True)
        self.assertEqual(len(rows), 2)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args.args[0], search.BLIPBIRD_URL)

    def test_first_failure_exits_nonzero(self, get):
        get.return_value = Mock(status_code=200, json=Mock(return_value={"status": "error"}))
        with patch.object(sys, "argv", ["search", "news"]), self.assertRaises(SystemExit) as result:
            search.main()
        self.assertEqual(result.exception.code, 1)
        self.assertEqual(get.call_args.kwargs["headers"]["X-API-Key"], "new")

    def test_positional_key_is_legacy(self, get):
        get.return_value = Mock(status_code=410)
        with patch.object(sys, "argv", ["search", "legacy", "news"]), self.assertRaises(SystemExit) as result:
            search.main()
        self.assertEqual(result.exception.code, 1)
        self.assertEqual(get.call_args.args[0], search.API_BASE_URL)
        self.assertEqual(get.call_args.kwargs["headers"]["X-API-Key"], "legacy")
