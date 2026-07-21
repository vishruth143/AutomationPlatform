# UI Playwright Adapter

A Playwright-based UI adapter plugging into the UAP Framework Core
(`../../src/uap`) via the Plugin/Adapter Contract. Lives outside the Core
on purpose — the Core's own dependency manifest never references Playwright
(see `tests/architecture/test_tool_agnostic.py` in the root project).

Tests are organized **per application under test**, and each application's
UI is modeled using the **Page Object Model (POM)** pattern.

```text
adapters/ui_playwright/
  apps/
    pta_automation/            # one folder per application
      login_adapter.py         # scenario/assertion logic (AdapterPlugin)
      pages/                   # Page Objects: locators + low-level actions only
        login_page.py
        logged_in_page.py
  tests/
    conftest.py                # shared config fixture (app-agnostic)
    test_pta_automation.py     # ALL tests for the pta_automation app, one file
```

`pta_automation` covers <https://practicetestautomation.com/>. To add tests
for another application, add a new `apps/<app_name>/` package (with its own
`pages/` and adapter) and a single `tests/test_<app_name>.py` file — no
changes needed to the shared `conftest.py` or pytest config. Keep every
scenario for one application in that one test file, regardless of which
feature/page it exercises — group tests by application, not by feature.

### Page Object Model convention

- **Page Objects** (`apps/<app_name>/pages/*.py`) only know about one page's
  locators and basic interactions (fill a field, click a button, read an
  error message). They never contain assertions.
- **Adapters** (`apps/<app_name>/*_adapter.py`) contain the scenario steps
  and assertions, built by composing Page Objects. This is also the class
  that implements the Core's `AdapterPlugin` contract.
- **Tests** (`tests/test_<app_name>.py`) just call the adapter's methods —
  they stay thin and readable.

## Setup

```powershell
cd adapters/ui_playwright
uv sync
uv run playwright install chromium firefox webkit
```

## Run the tests

```powershell
# defaults to the "qa" environment (config/environments/qa.yaml at the repo root)
uv run pytest -q

# target a different environment (same URL today, but the mechanism is environment-aware)
$env:UAP_ENV="stage"; uv run pytest -q
```

## Running against different browsers

By default, every test runs against **all three** Playwright engines
(Chromium, Firefox, WebKit) — e.g. 3 login test cases become 9 test runs
(`test_positive_login_succeeds[chromium]`, `[firefox]`, `[webkit]`, ...).

To restrict which engines run, set `UAP_BROWSERS` (comma-separated):

```powershell
# only Chromium
$env:UAP_BROWSERS="chromium"; uv run pytest -q

# Chromium + Firefox
$env:UAP_BROWSERS="chromium,firefox"; uv run pytest -q
```

## Where to find the report and logs

Each run writes to `adapters/ui_playwright/reports/` (created automatically,
overwritten on the next run, not committed to git):

- `reports/report.html` — an HTML test report (pass/fail summary per test).
  Open it directly in a browser, or double-click it in File Explorer.
- `reports/pytest.log` — a plain-text log of each scenario the adapter ran
  (via the Core's logging contract), e.g. `starting positive login scenario`,
  `positive login scenario passed`.

If a test fails, pytest also prints the failure (assertion diff, traceback)
directly to the terminal.

