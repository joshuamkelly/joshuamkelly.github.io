# CS 499 Software Design and Engineering Enhancement

Joshua Kelly. Enhanced from the CS 340 Animal Rescue Dashboard, documented April 19, 2026. This is the Module Three, Milestone Two software engineering artifact. Original coursework remains unchanged locally. The package contains explicitly redacted submission copies under `original/CS340_Animal_Rescue`. See `SUBMISSION_NOTES.md` at the package root.

## Run with synthetic demonstration data

Use Python 3.10 or newer. Tested with Python 3.10.13 on macOS.

```sh
cd enhancements/01_Software_Engineering
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
RESCUE_DEMO=1 python -m rescue_dashboard.app
```

Open http://127.0.0.1:8050. Stop with Ctrl+C. The synthetic fixture has 12 animals and displays a DEMO MODE notice. It is not shelter data and is never selected automatically when MongoDB fails. The runtime dependencies alone are in `requirements.txt`; pytest and Playwright are development dependencies.

## Run with MongoDB

Set `RESCUE_DEMO=0`, `MONGODB_URI`, `MONGODB_DATABASE` (default `aac`), and `MONGODB_COLLECTION` (default `animals`) in your process environment, then run `python -m rescue_dashboard.app`. `MONGODB_TIMEOUT_MS` defaults to 3000 and accepts 100 through 30000. `.env.example` documents the settings. The application does not load `.env` files.

Use a read-only account for the configured collection. Enter a credential-bearing URI through a private environment or secret manager, not in source, screenshots, or terminal history. URI credentials must be URL encoded where required by MongoDB. Authentication settings, including `authSource`, belong in the URI. No credentials from the original notebook are reused.

The application binds to localhost with debugging disabled. It has no login system or per-user database authorization and is intended for local coursework use. All records in the configured collection are the permitted scope. Browser session storage separates comparison lists, but is not an authentication boundary. Only permitted display fields are sent to the comparison view. IDs are revalidated against the server's collection on each shortlist operation.

MongoDB `_id` values may be ObjectId, integer, or a string of 1 to 100 letters, digits, underscores, or hyphens. A missing, unsupported, or duplicate ID produces a data-quality message. The shelter's `animal_id` remains a displayed attribute; it is not assumed to identify a unique database record.

## Use the dashboard

1. Choose a rescue category. All and Reset restore all records. Changing categories or clicking Reload data clears table selection, sorting, text filters, and page position.
2. Use the table's row radio button to select an animal. The map shows its location when valid coordinates are available.
3. Click Add to comparison. Select other animals and add them. Each animal appears in its own column, in addition order. Missing attributes appear as Unknown.
4. Choose a shortlist animal in the removal dropdown, then click Remove selected animal. Clear shortlist removes all entries.

The shortlist survives rescue-filter changes and page reloads within the same browser tab session. It holds up to 20 animals. Duplicate record IDs are rejected; two different animals with the same breed are allowed. An animal hidden by a table text filter cannot be added from a stale selection. The chart summarizes the table's filtered records across all native pages. The map deliberately requires an explicit current selection instead of silently mapping the first row. Map tiles require an internet connection.

## Tests

```sh
python -m pytest -q
```

By default, live MongoDB and browser tests skip explicitly. Unit, fixture, original-query regression, and HTTP callback tests run locally. Keep the package's `original` and `enhancements` directories together for original-query regression tests. Those tests execute only the two original filter functions, never notebook setup or credentials.

For the browser test, start the app in demo mode in another terminal, install a Playwright browser with `python -m playwright install chromium`, then run:

```sh
RESCUE_BROWSER_URL=http://127.0.0.1:8050 python -m pytest tests/test_browser.py -q
```

Alternatively set `RESCUE_BROWSER_EXECUTABLE` to an installed Chrome executable. The verified local run used Google Chrome on macOS. Browser tests create temporary sessions and use synthetic records only.

For a read-only live test, set `RESCUE_TEST_MONGODB_URI`, `RESCUE_TEST_DATABASE` (default `aac_test`), and `RESCUE_TEST_COLLECTION` (default `animals`). Use a known nonempty test collection and run `python -m pytest -m integration -q`. This test compares rescue-query IDs with expected fixture-style filtering of all fetched records. No database is created or seeded. A live known-data test remains outstanding.

## Architecture

- `app.py`: application factory, dependency injection, localhost startup, connection cleanup.
- `config.py`: validated environment settings; URI excluded from configuration representations.
- `repository.py`: read-only MongoDB access, connection reuse, safe errors, record normalization, explicit fixture repository.
- `domain.py`: original rescue criteria, stable-ID validation, shortlist transitions, missing-value and coordinate handling.
- `layout.py`: controls and browser-session store.
- `callbacks.py`: user interactions and trusted server-side record resolution.
- `presentation.py`: breed chart, selected-animal map, side-by-side comparison.
- `tests/`: isolated tests, original-query regression, HTTP callback verification, optional browser and live integration tests.

The table retains native client-side paging, sorting, and filtering. MongoDB still reads complete matching result sets. No server-side pagination, aggregation pipeline, indexes, query benchmarks, or CS 300 enhancement is included.

## Review and limitations

See `docs/IMPLEMENTATION.md` and `docs/TEST_RESULTS.md`. Dash DataTable is deprecated upstream but remains available in the pinned version. It was retained to preserve the original controls without adding a replacement grid framework. Plan a later migration before adopting Dash 5. The original logo file referenced by the notebook was not present in the supplied artifact. The enhanced header retains Joshua Kelly and Grazioso Salvare identification without requiring that missing image.

The submission notebook replaces historical username and password literals with required environment variables and clears saved outputs and execution metadata. The original CRUD module is unchanged. Local preserved coursework is not modified. See `REDACTIONS.json` and `SUBMISSION_NOTES.md` at the package root for provenance, exclusions, and exact redaction scope. Do not use the superseded PRIVATE archive for submission.
