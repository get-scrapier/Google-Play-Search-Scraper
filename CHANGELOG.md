# Changelog

All notable changes to `scrapier-google-play-search` are recorded here.
This project follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-10-28

First release. Wraps the `google-play-search` endpoint.

### Added

- `GooglePlaySearch` and `AsyncGooglePlaySearch`, with identical surfaces.
- `play_search`, `iter_play_search` and `play_search_page`, bounded by `max_items` and `max_pages`, with a repeated-cursor guard so a server that re-serves a cursor cannot bill an endless loop.
- `bulk()` and `job()` for the v1 background job form, with `Job`/`AsyncJob` handles that poll, wait and reattach by id.
- A typed error hierarchy under `ScrapierError`, including `InsufficientCreditsError` carrying `.balance` and `.required`, and `RateLimitError` carrying `.retry_after`. 429/503/5xx and transport failures retry with jittered backoff; 400/401/404 and a 402 about the balance do not.
- `scrapier-google-play-search` command-line tool, JSON-only on stdout.
- `fetch()` as an escape hatch for parameters not yet wrapped.
- `py.typed`, so type checkers see the annotations.

### Renamed parameters

The wire name is kept in `_params.py` and nowhere else:

- `query` for the wire's `queries`.
- `language` for the wire's `lang`.

### Notes on the API

Measured against the live endpoint and documented in the README rather
than smoothed over:

- **These rows are camelCase** -- ``appId``, ``scoreText`` -- while
``scrapier-google-play-apps`` returns the same concepts in snake_case as
``app_id`` and ``score_text``. Two endpoints, two conventions.

- **The v1 bulk form accepts no ``country``**, only the synchronous
method does.

- A package id or a Play Store URL in place of a keyword returns that
single app, which is a cheap way to look one up.

[0.1.0]: https://github.com/devscraper-007/scrapier-google-play-search/releases/tag/v0.1.0
