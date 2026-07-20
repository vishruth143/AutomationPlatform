---

description: "Task list for Unified Automation Platform Framework Core"
---

# Tasks: Unified Automation Platform Framework Core

**Input**: Design documents from `specs/001-framework-core/` (spec.md, plan.md, research.md, data-model.md, contracts/, quickstart.md)

**Tests**: Explicitly requested (Phase 4 - Validation). Unit, architecture, and integration tests are included.

**Organization note**: Per explicit user direction, tasks are organized into four custom implementation phases (Bootstrap → Framework Core → Plugin Infrastructure → Validation) rather than strictly by user-story priority. Story traceability ([US1]–[US5], mapping to spec.md's five user stories) is still applied wherever a task maps clearly to a story, particularly in Phase 4. No tasks are generated for Playwright, Selenium, Appium, Locust, httpx, or any API/UI/Mobile/Performance adapter — this feature delivers the tool-agnostic Framework Core only.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: Maps the task to a spec.md user story (US1–US5), where applicable
- File paths follow the structure defined in [plan.md](./plan.md)

---

## Phase 1: Project Bootstrap

**Purpose**: Repository, tooling, and CI foundation — nothing framework-specific yet.

- [x] T001 Create repository source layout per plan.md: `src/uap_framework_core/{configuration,logging,plugins,adapter_manager,di,events,execution,orchestrator,registry,health,aut,metadata,common}/` and `tests/{unit,integration,contract,architecture}/` directories. Actual layout deviates: package root is `src/uap/` (not `src/uap_framework_core/`); `configuration`→`config`, `common`→`core`; `aut` was never created (out of scope so far, no user story requires it yet); `tests/contract/` was never created (no separate contract-test phase was used — contract conformance is exercised via `tests/unit/plugins/test_plugin_validation.py` and the architecture tests instead).
- [x] T002 Initialize a `uv`-managed Python 3.11+ project at the repository root (`pyproject.toml`, `uv.lock`), naming the package `uap_framework_core` (depends on T001). Actual: `requires-python = ">=3.13"` (stricter than the 3.11+ asked for) and package name is `uap` — both pre-existing, accepted deviations (see naming-deviation notes throughout this file).
- [x] T003 [P] Configure linting (ruff) rules in `pyproject.toml` (depends on T002) — `[tool.ruff]` with `line-length = 100`, `target-version = "py313"`, `[tool.ruff.lint] select = ["E", "F", "I", "UP", "B"]`.
- [x] T004 [P] Configure formatting (ruff format) rules in `pyproject.toml` (depends on T002) — uses ruff's default formatter under the same `[tool.ruff]` table (no separate `[tool.ruff.format]` overrides needed). `uv run ruff format --check .` is clean across the whole repo.
- [x] T005 [P] Configure static typing checks (mypy, strict mode) in `pyproject.toml` (depends on T002) — `[tool.mypy]` with `python_version = "3.13"`, `strict = true`.
- [x] T006 [P] Configure test runner (pytest) settings and test discovery paths in `pyproject.toml` (depends on T002) — `[tool.pytest.ini_options]` with `testpaths = ["tests"]`, `pythonpath = ["src"]`.
- [x] T007 Add `__init__.py` to every subpackage created in T001 so the package tree imports cleanly (depends on T001) — applies to every `src/uap/**` subpackage; `tests/**` deliberately has NO `__init__.py` anywhere (pytest's rootless import mode), which is itself a documented, load-bearing convention (see the fixture-module naming lesson under T066).
- [x] T008 [P] Add CI foundation workflow running lint, format-check, type-check, and test jobs in `.github/workflows/ci.yml` (depends on T003, T004, T005, T006) — four independent jobs (`lint`, `format-check`, `type-check`, `test`) on `ubuntu-latest`, using `astral-sh/setup-uv` + `uv sync --locked --all-groups`. Running `uv run ruff format .` once was required first to fix 19 pre-existing files missing a trailing newline, so `format-check` would pass in CI.
- [x] T009 Document local dev setup (`uv sync`, lint/format/type/test commands) in `README.md` (depends on T002) — `README.md` now documents prerequisites, `uv sync`, the four verification commands, project layout, and the CI job summary.

**Checkpoint**: Project scaffolding, tooling, and CI are in place; no framework code exists yet.

---

## Phase 2: Framework Core

**Purpose**: Implement the Core's abstractions and default implementations for every major component identified in plan.md, using only the Python standard library (no Playwright/Selenium/Appium/Locust/httpx).

**⚠️ Depends on Phase 1 completion.**

### Configuration

- [x] T010 [P] Define the Configuration Profile abstraction (port) — implemented as `Configuration`/`ConfigurationProvider` in `src/uap/contracts/configuration.py` and `src/uap/config/configuration_provider.py` (depends on T007)
- [x] T011 [P] Implement the file-based configuration source loader — `src/uap/config/providers/yaml_configuration_provider.py` (depends on T010)
- [x] T012 [P] Implement the environment-variable configuration source loader — `src/uap/config/providers/environment_configuration_provider.py` (depends on T010)
- [x] T013 [P] Implement the command-line-override configuration source loader — `src/uap/config/providers/cli_configuration_provider.py` (depends on T010)
- [x] T014 Implement the deterministic precedence resolver (CLI > env vars > files > defaults) — `src/uap/config/configuration_manager.py` (depends on T011, T012, T013)
- [x] T015 Implement required-value validation with clear pre-execution errors — `ConfigurationManager.validate_required()` + `MissingConfigurationError` in `src/uap/config/configuration_exception.py` (depends on T014)

### Logging

- [x] T016 [P] Define the logging abstraction (port) — `src/uap/contracts/logger.py` (`Logger` ABC + `LogLevel`) (depends on T007)
- [x] T017 Implement the unified, verbosity-configurable logger — `src/uap/logging/logger.py` (`DefaultLogger`) + `src/uap/logging/log_record.py` (depends on T016, T015)
- [x] T018 Implement execution-correlation log enrichment (reads the correlation id from Execution Context) — `src/uap/execution/correlated_logging.py` (`get_correlated_logger()`). Deliberately placed under `execution/`, not `logging/`: plan.md's module boundaries only allow `logging` to depend on `common`, and allow `execution` to depend on `logging` (never the reverse), so the correlation glue must live on the `execution` side (depends on T017, T027)

### Dependency Injection

- [x] T019 [P] Define the DI container abstraction (port) — `src/uap/contracts/di_container.py` (depends on T007)
- [x] T020 Implement dependency resolution and substitution — `src/uap/di/dependency_container.py` (`DefaultDependencyContainer`, supports transient + singleton registration and substitution per FR-011) (depends on T019)

### Service Registry

- [x] T021 [P] Define the service registry abstraction (port) — `src/uap/contracts/service_registry.py` (depends on T007)
- [x] T022 Implement service registration/lookup-by-identity with conflict detection — `src/uap/registry/service_registry.py` (`DefaultServiceRegistry`) (depends on T021)
- [x] T023 Implement clear-error handling for lookups of unregistered service identities — `src/uap/registry/registry_exception.py` (`DuplicateServiceRegistrationError`, `ServiceNotRegisteredError`) (depends on T022)

### Event Bus

- [x] T024 [P] Define the event bus abstraction (port) — `src/uap/contracts/event_bus.py` (depends on T007)
- [x] T025 Implement synchronous, in-process publish/subscribe delivery (tolerating zero subscribers) — `src/uap/events/event_bus.py` (`InProcessEventBus`) + `src/uap/events/event.py` (`Event`) (depends on T024)

### Execution Context

- [x] T026 [P] Define the execution context abstraction (port) — `src/uap/contracts/execution_context.py` (depends on T007)
- [x] T027 Implement an isolated, concurrency-safe execution context (per-execution scope, not a global singleton) — `src/uap/execution/execution_context.py` (contextvars-based binding in `src/uap/execution/current.py`) (depends on T026)
- [x] T028 Implement nested per-layer sub-scopes within a parent execution context — `src/uap/execution/execution_sub_scope.py` (depends on T027)

### Execution Orchestrator

- [x] T029 [P] Define the execution orchestrator abstraction (port) — `src/uap/contracts/orchestrator.py` (`ExecutionOrchestrator`, `LayerRunner`) (depends on T007)
- [x] T030 Implement ordered adapter invocation and overall execution-flow coordination, delegating state storage to Execution Context — `src/uap/orchestrator/execution_orchestrator.py` (`DefaultExecutionOrchestrator.run()`; checks adapter activation via the injected `AdapterManager`, stores all outcomes on the context's sub-scopes) (depends on T029, T027, T034)
- [x] T031 Implement per-layer failure isolation coordination — `DefaultExecutionOrchestrator.run()` catches per-layer exceptions and inactive-adapter conditions, records them on that layer's `ExecutionSubScope`, and continues with the remaining layers (depends on T030, T028)
- [x] T032 Implement the common execution lifecycle stage driver (initialization / execution / teardown-reporting) — `DefaultExecutionOrchestrator.run()` transitions `context` through `LifecycleStage.EXECUTION` then `LifecycleStage.TEARDOWN_REPORTING` (depends on T030)

  Note: the orchestrator also publishes `layer.started`/`layer.succeeded`/`layer.failed` events through an injected `EventBus` for cross-cutting visibility, per plan.md's module boundary allowing `orchestrator` to depend on `events`.

### Adapter Manager

- [x] T033 [P] Define the adapter manager abstraction (port) — `src/uap/contracts/adapter_manager.py` (depends on T007)
- [x] T034 Implement the adapter activation/deactivation state machine — `src/uap/adapter_manager/adapter_manager.py` (`DefaultAdapterManager.activate()`/`deactivate()`) (depends on T033)
- [x] T035 Implement adapter readiness validation — `DefaultAdapterManager.activate()` raises `AdapterNotReadyError` for a descriptor whose `readiness_status` is not `LOADED` (`src/uap/adapter_manager/adapter_manager_exception.py`) (depends on T034)
- [x] T036 Implement adapter status exposure — `src/uap/adapter_manager/adapter_status.py` (`AdapterStatus`) + `DefaultAdapterManager.status()`/`statuses()` (depends on T034)

  Note: introduced a minimal `PluginDescriptor` (`src/uap/plugins/plugin_descriptor.py`, with `ContractConformance`/`ReadinessStatus` enums) ahead of Phase 3, since the Adapter Manager needs the read-only descriptor shape to manage. Phase 3 (T043–T049) will build the full plugin contract and discovery mechanism around this existing type rather than redefining it.

### Capability Registry & Framework Metadata

- [x] T037 [P] Define the capability registry abstraction (port) — `src/uap/contracts/capability_registry.py` (`CapabilityRegistry`) (depends on T007)
- [x] T038 Implement the capability registry (registered adapters/plugins, supported layers, supported execution modes) — `src/uap/metadata/capability_registry.py` (`DefaultCapabilityRegistry`, reading `AdapterManager.statuses()` and `ServiceRegistry.identities()` read-only) (depends on T037, T022, T036)
- [x] T039 [P] Define the framework metadata abstraction (port) — `src/uap/contracts/framework_metadata.py` (`FrameworkMetadata`) (depends on T007)
- [x] T040 Implement the framework metadata provider (version, registered plugins/adapters, supported layers, runtime environment info) — `src/uap/metadata/framework_metadata.py` (`DefaultFrameworkMetadata`, delegates all "what's available" questions to `CapabilityRegistry`, adds `version()` and `runtime_environment()` via stdlib `platform`) (depends on T039, T038)

  Note: plan.md's module-boundary table lists `metadata`'s allowed dependencies as `plugins` (read-only descriptors) and `registry` (read-only), but doesn't explicitly name `adapter_manager` there — while its Dependencies section explicitly states the Capability Registry depends on the Adapter Manager (T036) for adapter data. Since Plugin Discovery (Phase 3) does not yet maintain a live descriptor collection, and `health` is already explicitly granted the same read-only `adapter_manager` access, `metadata` also reads `AdapterManager.statuses()` read-only — consistent with the prose and with the `health` precedent.

### Health Service

- [x] T041 [P] Define the health check abstraction (port) — `src/uap/contracts/health_service.py` (`HealthService`) plus a `src/uap/contracts/health_reporter.py` (`HealthReporter`) capability a registered service may optionally implement to report its own health, and `src/uap/health/health_report.py` (`SubsystemStatus`, `HealthReport`) (depends on T007)
- [x] T042 Implement the pull-based health aggregator over the service registry and adapter manager, reporting per-subsystem status — `src/uap/health/health_service.py` (`DefaultHealthService.check()`: a service defaults to healthy unless it implements `HealthReporter`; an adapter is healthy when `AdapterStatus.active` is true, else reported unhealthy with its descriptor's `failure_reason` as detail) (depends on T041, T022, T036)

**Checkpoint**: All Framework Core abstractions and default implementations exist and are independently importable; no plugin/adapter wiring exists yet.

---

## Phase 3: Plugin Infrastructure

**Purpose**: Define the contracts adapters must satisfy and wire startup-time discovery into the Adapter Manager and Execution Orchestrator.

**⚠️ Depends on Phase 2 completion** (specifically Adapter Manager and Orchestrator).

- [x] T043 [P] Define the base plugin contract (identity, layer declaration, dependency declarations) — `src/uap/plugins/plugin_contract.py` (`Plugin`) (depends on T007)
- [x] T044 [P] Define the adapter contract extending the plugin contract with adapter-specific metadata — `src/uap/plugins/adapter_contract.py` (`AdapterPlugin(Plugin)`, adds `contract_version` for adapter-contract breaking-change detection) (depends on T043)
- [x] T045 Implement startup-time-only plugin/adapter discovery (no hot-reload) — `src/uap/plugins/plugin_discovery.py` (`PluginDiscovery.discover()`; takes `'module:ClassName'` targets, resolved once via `importlib`) (depends on T043, T044, T015)
- [x] T046 Implement contract-conformance validation that isolates a failing plugin without blocking discovery of the rest — `src/uap/plugins/plugin_validation.py` (`validate_conformance()`; any import/instantiation/inspection failure is captured as a failed `PluginDescriptor`, never raised) (depends on T045)
- [x] T047 Wire discovered, validated plugin descriptors into the Adapter Manager's activation lifecycle — `src/uap/adapter_manager/discovery_integration.py` (`register_discovered_adapters()`; registers every descriptor, activates only those with `readiness_status == LOADED`) (depends on T046, T034)
- [x] T048 [P] Define the lifecycle hook contract (startup/execution/shutdown participation) — `src/uap/core/lifecycle_hook.py` (`LifecycleHook`) (depends on T043)
- [x] T049 Wire lifecycle hook invocation into the Execution Orchestrator's lifecycle stage driver — `src/uap/orchestrator/lifecycle_hooks_integration.py` (`invoke_startup_hooks()`/`invoke_execution_hooks()`/`invoke_shutdown_hooks()`), called from `DefaultExecutionOrchestrator.run()` around the `EXECUTION`/`TEARDOWN_REPORTING` stage transitions (depends on T048, T032)

  Note: `LifecycleHook` (T048) was placed in `src/uap/core/` (this repo's `common`, per the existing `uap`/`uap_framework_core` package-naming deviation) rather than in `plugins/` as tasks.md's literal file path suggests. plan.md's module-boundary table explicitly forbids `orchestrator` from depending on `plugins`, so a contract referenced by both plugin authors and the Orchestrator must live in the one dependency-free leaf module every other module may depend on (`common`/`core`), not in `plugins`. This mirrors the earlier Logging/Execution correlation fix.

**Checkpoint**: Plugin/adapter/lifecycle-hook contracts are finalized; discovery → activation → orchestration wiring works end-to-end using test doubles (still no concrete UI/API/Mobile/Performance adapters).

---

## Phase 4: Validation

**Purpose**: Prove the Framework Core behaves as specified — unit-level, architecturally, and across integrated flows mapped to spec.md's user stories.

**⚠️ Depends on Phase 3 completion.**

### Unit Tests

- [x] T050 [P] Unit tests for configuration precedence and validation — `tests/unit/config/` (depends on T014, T015)
- [x] T051 [P] Unit tests for logging correlation — `tests/unit/logging/` and `tests/unit/execution/test_correlated_logging.py` (depends on T018)
- [x] T052 [P] Unit tests for DI resolution and substitution — `tests/unit/di/` (depends on T020)
- [x] T053 [P] Unit tests for service registry conflict detection and missing-service errors — `tests/unit/registry/` (depends on T023)
- [x] T054 [P] Unit tests for event bus delivery and zero-subscriber tolerance — `tests/unit/events/` (depends on T025)
- [x] T055 [P] Unit tests for execution context isolation and per-layer sub-scopes — `tests/unit/execution/` (depends on T028)
- [x] T056 [P] Unit tests for orchestrator invocation order and failure isolation — `tests/unit/orchestrator/test_execution_orchestrator.py` (depends on T031, T032)
- [x] T057 [P] Unit tests for adapter manager activation/readiness/status — `tests/unit/adapter_manager/` and `tests/unit/plugins/test_plugin_descriptor.py` (depends on T034, T035, T036)
- [x] T058 [P] Unit tests for capability registry and framework metadata — `tests/unit/metadata/test_capability_registry.py` and `tests/unit/metadata/test_framework_metadata.py` (depends on T038, T040)
- [x] T059 [P] Unit tests for health service aggregation and per-subsystem attribution — `tests/unit/health/test_health_service.py` (depends on T042)
- [x] T060 [P] Unit tests for plugin discovery, contract validation, and lifecycle hook registration — `tests/unit/plugins/test_plugin_discovery.py`, `tests/unit/plugins/test_plugin_validation.py`, `tests/unit/adapter_manager/test_discovery_integration.py`, `tests/unit/core/test_lifecycle_hook.py`, and `tests/unit/orchestrator/test_execution_orchestrator.py::test_run_invokes_lifecycle_hooks_in_order` (depends on T046, T048)

### Architecture Tests

- [x] T061 Architecture test asserting `common` remains a dependency-free leaf module — `tests/architecture/test_module_boundaries.py` (checks `src/uap/core/`, this repo's `common`, per the naming note above) (depends on T007)
- [x] T062 [P] Architecture test asserting no Core module imports an adapter package directly — `tests/architecture/test_no_adapter_imports.py` (AST-parses every `src/uap` file's imports; only stdlib, `uap.*`, and `yaml` are allowed — anything else would necessarily be a concrete adapter package) (depends on T045)
- [x] T063 [P] Architecture test asserting the module dependency graph matches plan.md's Module Boundaries table (no forbidden edges) — `tests/architecture/test_dependency_graph.py` (encodes the table as an allow-list per module and AST-parses each module's `uap.*` imports against it) (depends on T042, T049)
- [x] T064 [P] Architecture test asserting zero references to Playwright, Selenium, Appium, Locust, or httpx anywhere under `src/uap/` — `tests/architecture/test_tool_agnostic.py` (depends on T007)

  Note: shared AST-walking helpers for these tests live in `tests/architecture/_module_scan.py` (not a `test_*.py` file, so pytest does not collect it directly).

### Integration Tests

- [x] T065 [P] [US1] Integration test: configuration + logging correlation across simulated automation layers in `tests/integration/test_config_logging_flow.py` (depends on T015, T018)
- [x] T066 [P] [US2] Integration test: plugin discovery → adapter manager activation, with one non-conforming plugin isolated in `tests/integration/test_plugin_discovery_flow.py` (depends on T046, T047). Fixture plugins live in `tests/integration/integration_fixture_plugins.py` (not `fixture_plugins.py`, to avoid a global module-name collision with `tests/unit/plugins/fixture_plugins.py` under pytest's rootless import mode).
- [x] T067 [P] [US3] Integration test: DI resolves a declared dependency and registry surfaces conflict/missing-service errors in `tests/integration/test_di_registry_flow.py` (depends on T020, T023)
- [x] T068 [P] [US4] Integration test: concurrent isolated executions plus a combined multi-layer execution with per-layer failure isolation and event delivery in `tests/integration/test_execution_orchestration_flow.py` (depends on T031, T025)
- [x] T069 [P] [US5] Integration test: health report identifies one unhealthy service while other subsystems remain independently healthy in `tests/integration/test_health_flow.py` (depends on T042)
- [x] T070 Run all quickstart.md validation scenarios end-to-end as a scripted integration check in `tests/integration/test_quickstart_validation.py` (depends on T065, T066, T067, T068, T069)

**Checkpoint**: All unit, architecture, and integration validation for the Framework Core passes; the Core is ready for the first real adapter (UI, API, Mobile, or Performance) to be built against it in a future feature.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Bootstrap)**: No dependencies — start immediately.
- **Phase 2 (Framework Core)**: Depends on Phase 1 completion (specifically T007, package tree ready).
- **Phase 3 (Plugin Infrastructure)**: Depends on Phase 2 completion, specifically Adapter Manager (T033–T036) and Orchestrator (T029–T032).
- **Phase 4 (Validation)**: Depends on Phase 3 completion; architecture tests additionally require the full module graph (T042, T049) to exist.

### Component Dependency Notes (within Phase 2)

- Logging's correlation feature (T018) depends on Execution Context (T027) even though it is listed under Logging — Execution Context must exist first. Its implementation lives in `execution/correlated_logging.py` rather than inside the `logging` module itself, since `logging` may only depend on `common` (module boundaries forbid `logging` -> `execution`).
- The Execution Orchestrator (T030) depends on both Execution Context (T027) and Adapter Manager (T034) — it invokes adapters via the Adapter Manager and stores state via Execution Context, never directly.
- The Capability Registry (T038) and Framework Metadata provider (T040) depend on the Service Registry (T022) and Adapter Manager (T036) for the data they expose read-only.
- The Health Service (T042) depends on the Service Registry (T022) and Adapter Manager (T036) for per-subsystem status.

### Parallel Opportunities

- All Phase 1 tooling tasks marked [P] (T003–T006, T008) can run in parallel once T002 completes.
- Within Phase 2, each component's "define abstraction" task (T010, T016, T019, T021, T024, T026, T029, T033, T037, T039, T041) can run in parallel with the others once T007 completes — they touch different files with no cross-dependency at that point.
- Within Phase 3, T043, T044, and T048 (contract definitions) can run in parallel once T007 completes.
- In Phase 4, every unit test file (T050–T060) can run in parallel; all architecture tests except T061 can run in parallel; all integration tests except T070 can run in parallel.

---

## Parallel Example: Phase 2 Abstractions

```bash
# Once T007 completes, launch all "define abstraction (port)" tasks together:
Task: "Define the Configuration Profile abstraction (port) in src/uap_framework_core/configuration/ports.py"
Task: "Define the logging abstraction (port) in src/uap_framework_core/logging/ports.py"
Task: "Define the DI container abstraction (port) in src/uap_framework_core/di/ports.py"
Task: "Define the service registry abstraction (port) in src/uap_framework_core/registry/ports.py"
Task: "Define the event bus abstraction (port) in src/uap_framework_core/events/ports.py"
Task: "Define the execution context abstraction (port) in src/uap_framework_core/execution/ports.py"
Task: "Define the execution orchestrator abstraction (port) in src/uap_framework_core/orchestrator/ports.py"
Task: "Define the adapter manager abstraction (port) in src/uap_framework_core/adapter_manager/ports.py"
Task: "Define the capability registry abstraction (port) in src/uap_framework_core/metadata/capability_ports.py"
Task: "Define the framework metadata abstraction (port) in src/uap_framework_core/metadata/metadata_ports.py"
Task: "Define the health check abstraction (port) in src/uap_framework_core/health/ports.py"
```

---

## Implementation Strategy

### Foundation First

1. Complete Phase 1 (Bootstrap) — tooling and CI must be green before any framework code lands.
2. Complete Phase 2 (Framework Core) — every capability module's abstraction and default implementation, fully unit-testable in isolation.
3. Complete Phase 3 (Plugin Infrastructure) — contracts finalized, discovery/activation/orchestration wired using test doubles.
4. Complete Phase 4 (Validation) — unit, architecture, and integration tests all passing, including a full quickstart.md run-through.

### Incremental Delivery

1. Bootstrap → CI pipeline green on an empty, correctly structured project.
2. Framework Core → each component independently unit-tested as it lands (do not wait for all 11 components before writing its tests).
3. Plugin Infrastructure → contracts published and validated against test-double plugins before any real adapter work begins.
4. Validation → architecture tests should be added early in Phase 4 (or even alongside Phase 2/3 landings) since they act as a regression guard against module-boundary violations as more components are added.

### Explicitly Deferred (Not in This Task Set)

- UI, API, Mobile, or Performance adapters, and any dependency on Playwright, Selenium, Appium, Locust, or httpx — these belong to future, separate features per spec.md's Assumptions.
- The AUT (Application Under Test) abstraction module and Cross-Cutting Constraint auditing beyond T064 — out of scope for the four phases requested; can be scheduled as a follow-up task set if needed.

---

## Notes

- [P] tasks touch different files and have no unmet dependencies at the point they're launched.
- [Story] labels (US1–US5) appear only on Phase 4 integration tests, where they map directly to spec.md's five user stories.
- Every task above includes an exact file path and is scoped to a single, atomic unit of work.
- No task in this file creates a dependency on Playwright, Selenium, Appium, Locust, httpx, or any concrete UI/API/Mobile/Performance adapter.
