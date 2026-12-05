[![Google Play Search Scraper API by Scrapier](assets/banner.svg)](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper)

# Google Play Search Scraper for Python

Search Google Play apps by keyword and get names, ratings and developers as JSON. Built on the [Scrapier API](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper):
one HTTPS request, no headless browser to run, no parser to maintain.

[![tests](https://github.com/get-scrapier/Google-Play-Search-Scraper/actions/workflows/test.yml/badge.svg)](https://github.com/get-scrapier/Google-Play-Search-Scraper/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](pyproject.toml)
[![Get a free API key](https://img.shields.io/badge/Get_a_free_API_key-F4511E)](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper)

[Quickstart](#quickstart) · [Fields](#what-it-does) · [CLI](#command-line) · [FAQ](#faq)

## Quickstart

1. Get an API key from the [Scrapier dashboard](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper). No credit card needed to start.
2. Install:

   ```bash
   pip install git+https://github.com/get-scrapier/Google-Play-Search-Scraper
   ```

3. Run:

```python
from scrapier_google_play_search import GooglePlaySearch

client = GooglePlaySearch(api_key="sk_live_...")   # or set SCRAPIER_API_KEY

for app in client.iter_play_search("photo editor", max_items=40):
    print(app["appId"], app["title"], app["score"])
```

The same code is in [`examples/quickstart.py`](examples/quickstart.py).

## Use cases

- **App market research**
- **Competitor tracking**
- **ASO research**
- **Lead research**

## What it does

Walks Play Store app search results, ten a page. These are light rows --
title, developer, score, icon, price.

For the full app record, with description, installs, the rating
histogram and the developer's email, use ``scrapier-google-play-apps``,
which reads each app's own page.

Wraps the `google-play-search` endpoint, 10 rows a page.

## Three ways to call

```python
# 1. A list. For scripts and one-liners.
rows = client.play_search(query, max_items=100)

# 2. A generator. Streams, so you can stop early and stop paying.
for row in client.iter_play_search(query):
    handle(row)

# 3. A page at a time. You hold the cursor, so you can resume later.
page = client.play_search_page(query)
save(page.items)
while page.has_more:
    page = client.play_search_page(cursor=page.next_cursor)
    save(page.items)
```

A `Page` carries the rows plus the envelope:

```python
page.items          # the rows
page.next_cursor    # opaque string, or None
page.has_more       # bool
page.raw_responses  # upstream payloads, when raw_data=True
page.data           # the whole envelope
len(page)           # number of rows
```

## Fields you actually get back

Observed on live responses, not copied from a schema.

| Field | Notes |
|---|---|
| `appId`, `title`, `url` | identity -- **camelCase here** |
| `developer`, `developerId` | publisher |
| `score`, `scoreText` | rating as a float and as display text |
| `free`, `price` | pricing |
| `icon`, `summary` | presentation |
| `keyword` | echoes your query |

## Options

| Argument | What it does |
|---|---|
| `country` | Store country. |
| `language` | Store UI language. |

## Quirks worth knowing

**These rows are camelCase** -- ``appId``, ``scoreText`` -- while
``scrapier-google-play-apps`` returns the same concepts in snake_case as
``app_id`` and ``score_text``. Two endpoints, two conventions.

**The v1 bulk form accepts no ``country``**, only the synchronous method
does.

A package id or a Play Store URL in place of a keyword returns that
single app, which is a cheap way to look one up.

## Controlling what you spend

Each page is a billable request, so bound a broad walk:

```python
client.play_search(query, max_items=200)   # stop after 200 rows
client.play_search(query, max_pages=5)     # stop after 5 requests
```

`max_items` truncates mid-page rather than buying another page to fill a
quota. Checking your balance is free:

```python
print(client.credits())
print(client.account())
```

## Async

`AsyncGooglePlaySearch` exposes every method `GooglePlaySearch` does,
with identical arguments.

```python
import asyncio
from scrapier_google_play_search import AsyncGooglePlaySearch

async def main():
    async with AsyncGooglePlaySearch() as client:
        rows = await client.play_search(query)

asyncio.run(main())
```

## Bulk jobs

For hundreds of inputs, submit one background job instead of paging:

```python
job = client.bulk([...], max_items=1000)   # up to 10,000 per input
print(job.job_id, job.status)

rows = job.wait(timeout=1800, poll_interval=5)
```

Reattach from another process with `client.job(job_id)`, then read
`job.data`.

Submits are deduplicated server-side on the request parameters, so an
identical submit returns the job the first one created — including when
that job **failed**. Vary a parameter to force a fresh attempt.

## Errors

Everything derives from `ScrapierError`, so one `except` can catch the
lot while you still get to be specific when it matters.

```python
from scrapier_google_play_search import InsufficientCreditsError, RateLimitError, ScrapierError

try:
    rows = client.play_search(query)
except InsufficientCreditsError as exc:
    print(f"out of credits: {exc.balance} left, {exc.required} needed")
except RateLimitError as exc:
    print(f"slow down for {exc.retry_after}s")
except ScrapierError as exc:
    print(f"something else: {exc}")
```

| Exception | When |
|---|---|
| `ConfigurationError` | no API key, or a reserved parameter was passed |
| `TransportError` | the request never got a response |
| `BadRequestError` | 400 — bad input |
| `AuthenticationError` | 401 — bad or missing key |
| `InsufficientCreditsError` | 402 with a balance — carries `.balance` and `.required` |
| `NotFoundError` | 404 |
| `RateLimitError` | 429 — carries `.retry_after` |
| `ScrapeTimeoutError` | 504 — the scrape itself ran out of time |
| `ServiceUnavailableError` | 503 |
| `ServerError` | 5xx |
| `JobFailedError` | a bulk job finished in `failed` — carries `.errors` |
| `APIError` | the base for anything with a status code |

429, 503, 5xx and transport failures are retried automatically with
jittered backoff that honours `Retry-After`. 400, 401, 404 and a 402
about your balance are not — retrying those only wastes time.

## Command line

```bash
export SCRAPIER_API_KEY=sk_live_...

scrapier-google-play-search <query> --max-items 50 --jsonl
```

JSON on stdout and nothing else, so it pipes. Global flags (`--api-key`,
`--base-url`, `--timeout`, `--jsonl`, `--indent`) work anywhere on the
line. Exit codes: `0` success, `2` usage or configuration, `3` API
error.

## Client reference

```python
GooglePlaySearch(
    api_key=None,        # falls back to $SCRAPIER_API_KEY
    base_url=None,       # falls back to $SCRAPIER_BASE_URL, then the default
    timeout=160.0,
    max_retries=3,       # for 429/503/5xx and transport failures
    http_client=None,    # bring your own httpx.Client
)
```

The key is sent in the `X-API-Key` header only — never in a URL or a
request body, so it will not end up in a proxy log.

Every call also accepts `method="GET"` if you would rather the
parameters went in the query string, `use_proxy=True` to route the
scrape through Scrapier's proxy pool, and `raw_data=True` to get the
upstream payloads instead of parsed rows.

Python 3.9+. The only dependency is `httpx`. Ships `py.typed`.

## FAQ

### Is this Google Play Search Scraper free?
The client code is MIT-licensed. It needs a Scrapier API key, and requests are
billed in credits; failed requests are not billed. See
[pricing](https://scrapier.io/pricing?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper). You can start without a credit card.

### Do I need proxies or a headless browser?
No. The scrape runs on Scrapier's servers and returns JSON.

### How do I scrape in bulk?
Use [bulk jobs](#bulk-jobs): submit many inputs as one background job, then `job.wait()`.

### Can an AI agent use this?
Yes. See [`AGENTS.md`](AGENTS.md), or connect the
[Scrapier MCP server](https://docs.scrapier.io/ai/mcp/?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper).

## More from Scrapier

180+ endpoints across 35+ platforms: [browse them all](https://github.com/get-scrapier).

## Support

[Open an issue](https://github.com/get-scrapier/Google-Play-Search-Scraper/issues) or read the [docs](https://docs.scrapier.io/?utm_source=github&utm_medium=referral&utm_content=google-play-search-scraper).

## License

MIT. See [LICENSE](LICENSE).
