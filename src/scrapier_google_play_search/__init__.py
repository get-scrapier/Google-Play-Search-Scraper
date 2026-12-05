"""Official Python client for the Scrapier ``google-play-search`` endpoint.

Search the Google Play Store by keyword, with light app cards.

Walks Play Store app search results, ten a page. These are light rows --
title, developer, score, icon, price.

For the full app record, with description, installs, the rating
histogram and the developer's email, use ``scrapier-google-play-apps``,
which reads each app's own page.

::

    from scrapier_google_play_search import GooglePlaySearch

    client = GooglePlaySearch(api_key="sk_live_...")   # or $SCRAPIER_API_KEY

    for app in client.iter_play_search("photo editor", max_items=40):
        print(app["appId"], app["title"], app["score"])

For many inputs at once there is ``client.bulk(...)``, which submits a
background job instead of paging.

:class:`AsyncGooglePlaySearch` is the same surface, awaited.

One package per endpoint: this one wraps ``google-play-search`` and
nothing else. See the README for the other Scrapier endpoint packages.

Create a key at https://app.scrapier.io/dashboard/api-keys.
"""
from ._endpoints import ENDPOINT, ITEMS_KEY, SLUG, BULK_INPUT_KEY
from ._http import DEFAULT_BASE_URL, ENV_API_KEY, ENV_BASE_URL
from ._version import __version__
from .async_client import AsyncGooglePlaySearch
from .client import GooglePlaySearch
from .errors import (
    APIError,
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InsufficientCreditsError,
    JobFailedError,
    NotFoundError,
    RateLimitError,
    ScrapeTimeoutError,
    ScrapierError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
)
from .jobs import AsyncJob, Job
from .models import Page

__all__ = [
    "__version__",
    "GooglePlaySearch",
    "AsyncGooglePlaySearch",
    "Page",
    "Job",
    "AsyncJob",
    "ScrapierError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "ScrapeTimeoutError",
    "ServerError",
    "JobFailedError",
    "DEFAULT_BASE_URL",
    "ENV_API_KEY",
    "ENV_BASE_URL",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "BULK_INPUT_KEY",
]
