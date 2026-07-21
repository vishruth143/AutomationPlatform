# Unified Automation Platform (UAP)

## What is this?

Imagine you have automated tests for a website (UI), an API, a mobile app, and
a performance/load test — today each of those usually needs its **own**
setup for things like reading config files, logging, and reporting results.
UAP solves that by giving every kind of test the **same shared foundation**,
so teams don't reinvent config/logging/reporting for every new tool.

This repository is split into two parts:

1. **The Framework Core** (`src/uap/`) — the shared foundation described
   above. It knows nothing about Playwright, Selenium, Appium, httpx, or any
   other testing tool. It only provides generic building blocks.
2. **Adapters** (`adapters/`) — small, separate projects that plug a real
   tool (like Playwright) into the Core. `adapters/ui_playwright/` is the
   first example: it uses Playwright to test a real website, while relying
   on the Core for configuration.

Think of the Core as electrical wiring and sockets in a house, and an adapter
as the lamp you plug into it. You can add a new lamp (a new tool/adapter)
without rewiring the house.

## What can it do? (plain-language tour)

| Capability | Lives in | What it means in practice |
|---|---|---|
| **Configuration** | `src/uap/config/` | Load settings (like a website's URL) from YAML files, environment variables, or dictionaries — one consistent way, for any environment (`qa`, `dev`, `stage`, `prod`). |
| **Logging** | `src/uap/logging/` | Every log line from every test/layer can be traced back to the same run, even when things happen in different components. |
| **Plugin & adapter discovery** | `src/uap/plugins/`, `src/uap/discovery/` | Drop in a new adapter (e.g. a Selenium or API adapter) and the Core finds and validates it automatically — no Core code changes needed. |
| **Dependency injection & service registry** | `src/uap/di/`, `src/uap/registry/` | Components declare what they need (e.g. "give me the configuration service") instead of constructing it themselves — keeps code decoupled and testable. |
| **Event bus** | `src/uap/events/` | Components can publish/subscribe to notifications (e.g. "test started", "test finished") without knowing about each other directly. |
| **Execution context & orchestration** | `src/uap/execution/`, `src/uap/orchestrator/` | Tracks the state of a run and coordinates multiple layers (UI + API + Mobile) in one shared run, isolating failures so one layer failing doesn't stop the others. |
| **Health checks** | `src/uap/health/` | A simple way for any component to report "I'm OK" or "I'm broken" before a run starts. |
| **Common utilities & contracts** | `src/uap/utils/`, `src/uap/contracts/` | Shared helper code and the interfaces every adapter must implement. |

None of this requires any specific testing tool — that's the point. The
tool-specific code lives entirely in `adapters/`.

## A 5-minute tutorial: how a real adapter uses the Core

`adapters/ui_playwright/` is a real, working example that tests
[practicetestautomation.com](https://practicetestautomation.com/)'s login
page with Playwright. Tests are grouped **per application** under
`apps/<app_name>/`, and each application's pages are modeled with the
**Page Object Model (POM)** pattern — locators/actions live in a `pages/`
package, separate from the scenario logic. Here's the pattern, simplified:

```python
# apps/pta_automation/pages/login_page.py — knows the page's locators only
class LoginPage:
    def __init__(self, page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url

    def login(self, username: str, password: str) -> None:
        self._page.fill("#username", username)
        self._page.fill("#password", password)
        self._page.click("#submit")


# apps/pta_automation/login_adapter.py — scenario logic + the Core contract
from uap.plugins.adapter_contract import AdapterPlugin

class PlaywrightLoginAdapter(AdapterPlugin):
    """Every adapter implements the Core's AdapterPlugin contract."""

    @property
    def identity(self) -> str:
        return "ui.playwright.pta_automation.login"  # unique name the Core discovers it by

    @property
    def layer(self) -> str:
        return "ui"                    # which automation layer this belongs to

    @property
    def dependencies(self) -> list[str]:
        return ["configuration"]       # services this adapter needs from the Core

    def run_positive_login(self) -> None:
        login_page = LoginPage(page, self._base_url)
        login_page.login("student", "Password123")
        # ... assertions go here ...
```

The adapter asks the Core's `ConfigurationManager` for the website URL
(read from `config/environments/qa.yaml`) instead of hard-coding it — so the
same test can run against `dev`, `stage`, or `prod` just by changing which
environment file is loaded. See `adapters/ui_playwright/README.md` for the
full structure and how to run it yourself.

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) for dependency management and running commands

## Local dev setup

Install all dependencies (including the dev group):

```powershell
uv sync
```

## Common commands

Run the test suite:

```powershell
uv run pytest
```

Run lint checks:

```powershell
uv run ruff check .
```

Check formatting (without modifying files):

```powershell
uv run ruff format --check .
```

Apply formatting:

```powershell
uv run ruff format .
```

Run static type checks (strict mode):

```powershell
uv run mypy src
```

## Project layout

- `src/uap/` — Framework Core source, organized by capability module
  (`config`, `logging`, `di`, `registry`, `events`, `execution`,
  `adapter_manager`, `orchestrator`, `metadata`, `health`, `plugins`,
  `core`, `contracts`). Tool-agnostic — no testing tool is imported here.
- `tests/unit/` — unit tests, mirroring `src/uap/`'s module layout.
- `tests/architecture/` — automated checks of the module dependency
  boundaries defined in `specs/001-framework-core/plan.md`, and a
  tool-agnosticism guard.
- `tests/integration/` — end-to-end flows across modules, mapped to the
  spec's user stories, plus a scripted run of every `quickstart.md`
  validation scenario.
- `specs/001-framework-core/` — the feature's spec, plan, research,
  data model, contracts, quickstart guide, and task list.
- `adapters/` — real, tool-specific adapters, each its own separate uv
  project (own `pyproject.toml`/`.venv`) that depends on the Core.
  `adapters/ui_playwright/` is the first example (Playwright + a real
  website). New adapters (Selenium, API, Mobile, Performance, ...) live
  alongside it the same way.
- `config/environments/` — shared, non-tool-specific config per environment
  (`qa.yaml`, `dev.yaml`, `stage.yaml`, `prod.yaml`), used by adapters via
  the Core's `ConfigurationManager`.

## CI

`.github/workflows/ci.yml` runs four independent jobs on every push and pull
request: lint (`ruff check`), format check (`ruff format --check`), type
check (`mypy` strict), and test (`pytest`).
