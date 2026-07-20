# Unified Automation Platform — Framework Core

A tool-agnostic automation framework core (UI / API / Mobile / Performance layers
plug in as adapters). This repository contains the **Framework Core** only:
configuration, logging, dependency injection, service registry, event bus,
execution context/orchestration, plugin/adapter discovery, capability
metadata, and health reporting. No UI/API/Mobile/Performance tooling
(Playwright, Selenium, Appium, Locust, httpx, etc.) is referenced here — see
`specs/001-framework-core/` for the full spec, plan, and task list.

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
  `core`, `contracts`).
- `tests/unit/` — unit tests, mirroring `src/uap/`'s module layout.
- `tests/architecture/` — automated checks of the module dependency
  boundaries defined in `specs/001-framework-core/plan.md`, and a
  tool-agnosticism guard.
- `tests/integration/` — end-to-end flows across modules, mapped to the
  spec's user stories, plus a scripted run of every `quickstart.md`
  validation scenario.
- `specs/001-framework-core/` — the feature's spec, plan, research,
  data model, contracts, quickstart guide, and task list.

## CI

`.github/workflows/ci.yml` runs four independent jobs on every push and pull
request: lint (`ruff check`), format check (`ruff format --check`), type
check (`mypy` strict), and test (`pytest`).
