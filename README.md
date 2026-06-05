# facebook-ads-library-mcp-exploration-20260605

This repo is a learning experiment by Steven Li based on [proxy-intell/facebook-ads-library-mcp](https://github.com/proxy-intell/facebook-ads-library-mcp).

It is not affiliated with the original project. It records one day's experiment with the codebase.

## What's different from upstream

- Added `pytest` to `requirements.txt` as a dev dependency.
- Added a `NullHandler` to `src/logger.py` so tests don’t emit “No handlers could be found for logger” warnings.
- Created a `tests/` package with a shared `conftest.py` that sets environment variables and mocks `requests.get`/`requests.post`.
- Wrote `tests/test_scrapecreators_service.py` – 9 test functions covering API key retrieval, credit status checks, platform ID lookups, ad fetching, and batch operations.
- Wrote `tests/test_media_cache_service.py` – 5 test functions covering cache storage, retrieval, cleanup, video caching, and analysis result caching.
- Wrote `tests/test_gemini_service.py` – 6 test functions covering API key retrieval, model configuration, video upload, analysis, and file cleanup.

7 files total. Roughly 250 lines of test code added, plus small modifications to 2 existing files.

## Status

This repo is not maintained. Issues filed here will not be addressed. If you want the maintained version of the project, use [the upstream repo](https://github.com/proxy-intell/facebook-ads-library-mcp).

If something here is useful, port it upstream yourself or open an issue on the upstream repo with a link to this work.



## License

The original LICENSE file is preserved verbatim in this repository.

## Upstream attribution

Original project: proxy-intell/facebook-ads-library-mcp
Upstream commit at fork time: ac56ff0c5879a1c970b5970b211709f7184eaa7a
