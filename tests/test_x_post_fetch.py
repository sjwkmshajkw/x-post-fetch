import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import x_post_fetch as xpf


class ParseInputTest(unittest.TestCase):
    def test_status_url(self):
        self.assertEqual(
            xpf.parse_input("https://x.com/someuser/status/1234567890"),
            {"kind": "status", "id": "1234567890", "user": "someuser"},
        )

    def test_twitter_url_with_query(self):
        parsed = xpf.parse_input(
            "https://twitter.com/someuser/status/42?s=20&t=abc"
        )
        self.assertEqual(parsed["id"], "42")
        self.assertEqual(parsed["kind"], "status")

    def test_bare_id(self):
        self.assertEqual(
            xpf.parse_input("987654321"),
            {"kind": "status", "id": "987654321", "user": None},
        )

    def test_i_web_status(self):
        parsed = xpf.parse_input("https://x.com/i/web/status/555")
        self.assertEqual(parsed, {"kind": "status", "id": "555", "user": None})

    def test_article_url(self):
        parsed = xpf.parse_input("https://x.com/i/article/777")
        self.assertEqual(parsed["kind"], "article")
        self.assertEqual(parsed["id"], "777")

    def test_rejects_non_post_urls(self):
        self.assertIsNone(xpf.parse_input("https://x.com/someuser"))
        self.assertIsNone(xpf.parse_input("https://example.com/status/1"))
        self.assertIsNone(xpf.parse_input("not a url"))


class SyndicationTokenTest(unittest.TestCase):
    def test_token_is_alphanumeric(self):
        token = xpf.syndication_token("1234567890123456789")
        self.assertTrue(token)
        self.assertTrue(token.isalnum())

    def test_token_is_deterministic(self):
        self.assertEqual(
            xpf.syndication_token("42"), xpf.syndication_token("42")
        )


class FxArticleTest(unittest.TestCase):
    def test_markdown_entities_are_kept(self):
        status = {
            "article": {
                "id": "1",
                "title": "T",
                "content": {
                    "blocks": [
                        {
                            "type": "atomic",
                            "text": "",
                            "entityRanges": [{"key": 0}],
                        },
                        {"type": "unstyled", "text": "body text"},
                    ],
                    "entityMap": [
                        {
                            "key": 0,
                            "value": {
                                "type": "MARKDOWN",
                                "data": {"markdown": "```\ncode block\n```"},
                            },
                        }
                    ],
                },
            }
        }
        art = xpf.fx_article_obj(status)
        self.assertTrue(art["full_text_available"])
        self.assertIn("code block", art["full_text"])
        self.assertIn("body text", art["full_text"])


if __name__ == "__main__":
    unittest.main()
