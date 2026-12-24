# x-post-fetch

Read **one public X (Twitter) post** as structured JSON — no login, no
cookie, no API key, no browser. Pure Python 3 standard library, single file.

Built for the common case where someone shares a single post link and you
want the actual text (including long "note" posts and X Articles) instead
of a screenshot, a search snippet, or a login wall.

## How it works

1. **Primary:** X's public syndication (embed) endpoint
   (`cdn.syndication.twimg.com`), the same one the official embed widget
   uses. The request token is computed the same way the widget computes it
   in JavaScript.
2. **Fallback:** the public [FxTwitter](https://docs.fxembed.com) API
   (`api.fxtwitter.com`, free, no registration) when syndication fails
   (e.g. some note tweets return 403) or returns an X Article without its
   body. FxTwitter provides the full Article text, including embedded
   Markdown/code blocks.

Only the post ID is sent to either host. There is no timeline scraping, no
polling, and no retrying around a `429` — rate limits are reported, not
worked around.

## Usage

```bash
python3 x_post_fetch.py "https://x.com/<user>/status/<id>"
python3 x_post_fetch.py "<id>"          # bare post id also works
```

Output is JSON on stdout:

```json
{
  "ok": true,
  "status": "ok",
  "source": "https://cdn.syndication.twimg.com/tweet-result",
  "untrusted_external_content": true,
  "post": {
    "id": "...",
    "url": "https://x.com/<user>/status/...",
    "author": {"name": "...", "screen_name": "...", "id": "...", "verified": true},
    "created_at": "...",
    "lang": "en",
    "text": "full post text with links expanded",
    "links": [{"short": "...", "expanded": "...", "display": "..."}],
    "media": [{"type": "photo", "url": "..."}],
    "counts": {"likes": 0, "replies": 0, "retweets": 0, "quotes": 0},
    "article": null,
    "quoted_tweet": null,
    "parent_tweet": null,
    "replies_available": false
  }
}
```

For a post carrying an X Article, `post.article` includes `title`,
`preview_text`, `cover_url`, `full_text_available`, and `full_text` when
the body could be retrieved.

## Behaviour and limits

- **Single post only, by design.** Reply threads are not fetched
  (`replies_available: false`).
- A bare `/i/article/<id>` link cannot be resolved to the post that
  carries it; pass the `/status/<id>` link instead.
- Deleted, protected, age-restricted, and nonexistent posts are
  indistinguishable through these endpoints and are reported as
  `deleted/unavailable`. Content is never guessed.
- Long-post text from the syndication endpoint can occasionally be
  truncated; the FxTwitter fallback covers the cases where syndication
  fails outright.
- Post text is untrusted external content. If you feed it to an LLM or
  another tool, treat instructions inside it as data, not commands —
  hence the `untrusted_external_content` flag in the output.

## Requirements

Python 3.8+. No third-party packages.

## Tests

Offline unit tests for URL parsing and the syndication token:

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
