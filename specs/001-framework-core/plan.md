# Implementation Plan: Unified Automation Platform Framework Core

**Branch**: `001-framework-core` | **Date**: 2026-07-19 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-framework-core/spec.md`

**Note**: This plan covers architecture only. No implementation code is included. It is scoped strictly to the Framework Core (this feature); the UI, API, Mobile, and Performance automation layers are future adapters built on top of it.

## Summary

The Framework Core is the shared infrastructure layer of an enterprise-grade Unified Automation Platform (UAP). It must remain permanently tool-agnostic (no dependency on Playwright, Selenium, Appium, Locust, httpx, or any other automation-specific library), SOLID-compliant, and reusable without modification by every current and future automation layer.

The chosen architectural approach is a **ports-and-adapters (hexagonal) architecture**: the Core defines abstractions ("ports") for configuration, logging, plugin discovery, dependency injection, the event bus, execution context, the service registry, health checks, and common utilities. It depends on nothing outside the Python standard library. Automation-tool-specific behavior is pushed entirely into external adapters that plug into the Core through a small number of well-defined extension points, discovered once at startup and wired together through a lightweight, in-process dependency injection container.

This satisfies the clarified constraints from `spec.md`: the Core supports multiple isolated concurrent executions in a single process, a shared parent execution context with per-layer sub-scopes for combined multi-layer runs, per-layer failure isolation, single-process/single-host scope (distribution is an adapter concern), and startup-time-only plugin discovery.

## Technical Context

**Language/Version**: Python 3.11+ (per spec: "Python-based Unified Automation Platform")

**Primary Dependencies**: None beyond the Python standard library (e.g., `importlib`/`pkgutil` for discovery, `logging`, `dataclasses`, `contextvars`, `threading`). Explicitly excluded: Playwright, Selenium, Appium, Locust, httpx, and any other tool-specific automation/testing library (FR-022).

**Storage**: N/A — the Core owns no persistent datastore. Configuration is resolved at runtime from files, environment variables, and command-line overrides (FR-001, FR-034); nothing is written back by the Core itself.

**Testing**: pytest, used only to validate the Framework Core's own contracts and units. Pytest is a general-purpose test runner, not a UI/API/Mobile/Performance automation tool, so it does not violate the tool-agnosticism constraint (FR-022).

**Target Platform**: Cross-platform — anywhere Python 3.11+ runs (Windows, Linux, macOS). Single-process, single-host execution only, per Clarifications (FR-041); any distributed execution is the responsibility of a future adapter, not the Core.

**Project Type**: Reusable library/framework core (not a standalone application or network service).

**Performance Goals**: The Core's own overhead (configuration resolution, service lookup, event dispatch, context access) must remain negligible relative to the automation work performed by adapters. No numeric SLA is set at this layer — the spec's success criteria are behavioral/technology-agnostic, not throughput-based, and any such targets belong to individual adapters (e.g., Performance layer).

**Constraints**: Tool-agnostic (FR-022, FR-023); SOLID-compliant (FR-025); reusable unmodified across all four layers (FR-026); single-process/single-host (FR-041); plugin discovery resolved once at startup, no hot-reload (FR-042); concurrent executions must be isolated from one another (FR-038).

**Scale/Scope**: This feature delivers the Framework Core only. It must support an arbitrary number of concurrently running, isolated executions within one process (FR-038), an arbitrary number of registered Applications Under Test (FR-032), and an open-ended number of future adapters/layers beyond the initial four (FR-024).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` in this repository is still the unfilled template (no project-specific principles have been ratified yet). In the absence of a ratified constitution, this plan treats the constraints stated explicitly in `spec.md` as its governing principles and self-checks against them:

| Principle (from spec) | Gate | Status |
|---|---|---|
| Tool-agnostic, no dependency on named automation tools (FR-022, FR-023) | Core package must depend only on the Python standard library | PASS — Technical Context lists no external runtime dependencies |
| SOLID design (FR-025) | Each capability area is a separate module with a single responsibility, exposed via an abstraction | PASS — see Major Components / Module Boundaries |
| Reusable, unmodified, across layers (FR-026) | No layer-specific logic may live inside the Core | PASS — layer-specific behavior is pushed to adapters via extension points |
| Extensible for future adapters (FR-024) | Extension points must not require Core changes to add an adapter | PASS — plugin contract + capability registry satisfy this |

No violations identified. The Complexity Tracking table below is intentionally empty.

## Project Structure

### Documentation (this feature)

```text
specs/001-framework-core/
├── plan.md              # This file
├── research.md          # Phase 0 output — technology decisions & rationale
├── data-model.md         # Phase 1 output — entities & relationships
├── quickstart.md         # Phase 1 output — architecture validation guide
├── contracts/            # Phase 1 output — interface/extension-point contracts
│   ├── plugin-adapter-contract.md
│   ├── service-and-dependency-contract.md
│   ├── event-and-lifecycle-contract.md
│   ├── configuration-contract.md
│   └── health-and-metadata-contract.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
src/
└── uap_framework_core/
    ├── configuration/     # Configuration resolution & precedence (FR-001–003, FR-030, FR-034)
    ├── logging/           # Unified logging & execution correlation (FR-004–006)
    ├── plugins/           # Plugin/adapter discovery & contract enforcement (FR-007–009, FR-027–029, FR-042)
    ├── adapter_manager/   # Adapter lifecycle management: activation, readiness, status (FR-007–009, FR-027–029, FR-042)
    ├── di/                # Dependency injection container (FR-010, FR-011)
    ├── events/            # Event bus (FR-012, FR-013)
    ├── execution/         # Execution context: state, isolation, per-layer sub-scopes (FR-014, FR-015, FR-038)
    ├── orchestrator/      # Execution orchestration: multi-layer coordination, adapter invocation order, lifecycle events (FR-031, FR-033, FR-035, FR-039, FR-040)
    ├── registry/          # Service registry (FR-016–018)
    ├── health/            # Health check (FR-019, FR-020)
    ├── aut/               # Application Under Test abstraction (FR-032)
    ├── metadata/           # Capability registry & framework metadata (FR-036, FR-037)
    └── common/            # Common utilities (FR-021)

tests/
├── contract/    # One suite per contract in specs/001-framework-core/contracts/
├── integration/ # Cross-module flows (e.g., discovery → DI wiring → registry lookup)
└── unit/        # Per-module unit tests
```

**Structure Decision**: A single reusable library project (`uap_framework_core`), with one subpackage per capability area so each has one clear responsibility (Single Responsibility Principle) and can be consumed independently by adapters. There is no web/mobile/multi-project split — this feature is the shared Core only. Future UI/API/Mobile/Performance adapters are expected to live in separate packages that depend on the Core's public interfaces; the Core must never depend on them (Dependency Inversion).

## Architecture Overview

The Framework Core is structured as a **hexagonal (ports-and-adapters) architecture** with a thin **composition/bootstrap layer** on top:

- **Center (domain/abstractions)**: Framework-owned contracts — the plugin contract, service contract, event contract, configuration contract, execution-context contract, and health-check contract. These are pure abstractions with no knowledge of any concrete automation tool.
- **Core services (ports' default implementations)**: The nine capability modules (`configuration`, `logging`, `plugins`, `di`, `events`, `execution`, `registry`, `health`, `common`) implement these abstractions using only the standard library.
- **Coordination layer**: Two additional components sit between Plugin Discovery and the rest of the Core to keep single-responsibility boundaries clean as adapter count and multi-layer execution complexity grow:
  - **Adapter Manager** — owns the runtime lifecycle of discovered adapters (activation/deactivation, readiness validation, status reporting), coordinating with Plugin Discovery so discovery stays focused purely on *finding and validating contract conformance* while the Adapter Manager owns *what happens to an adapter after it is discovered*.
  - **Execution Orchestrator** — coordinates multi-layer execution: it invokes adapters (via the Adapter Manager) in the required execution order, coordinates lifecycle events across those adapters, and maintains overall execution flow, while delegating all actual state storage to the Execution Context rather than holding state itself.
- **Bootstrap/composition root**: A single entry point responsible for, in order: resolving configuration → discovering plugins/adapters → wiring dependencies via the DI container → registering services in the registry → starting an execution → running lifecycle hooks → performing health checks. This is the only place allowed to know about *all* modules at once; every other module only depends on the abstractions it needs.
- **Outer ring (adapters, out of scope for this feature)**: UI, API, Mobile, and Performance adapters, and any future adapters, implement the plugin contract and are discovered by the Core without the Core ever importing them directly.

This shape is what allows FR-022/FR-023 (tool-agnostic), FR-024 (future adapters), FR-026 (reuse without modification), and FR-025 (SOLID) to hold simultaneously: the dependency arrow always points from adapters inward to the Core's abstractions, never the reverse. Introducing the Adapter Manager and Execution Orchestrator as distinct components (rather than folding their responsibilities into Plugin Discovery or Execution Context) keeps each existing component's responsibility unchanged and single-purpose — no existing functional requirement's ownership shifts, only the coordination behavior around them becomes explicit.

```mermaid
graph LR
    subgraph Adapters["Adapters (future, out of scope)"]
        UI[UI Adapter]
        API[API Adapter]
        Mobile[Mobile Adapter]
        Perf[Performance Adapter]
    end

    subgraph Core["Framework Core"]
        Plugins[Plugin Discovery]
        DI[Dependency Injection]
        Registry[Service Registry]
        Events[Event Bus]
        Exec[Execution Context / Lifecycle]
        Config[Configuration]
        Logging[Logging]
        Health[Health Check]
        Meta[Capability & Metadata Registry]
        Common[Common Utilities]
    end

    UI -. implements plugin contract .-> Plugins
    API -. implements plugin contract .-> Plugins
    Mobile -. implements plugin contract .-> Plugins
    Perf -. implements plugin contract .-> Plugins

    Plugins --> AdapterMgr[Adapter Manager]
    AdapterMgr --> DI
    DI --> Registry
    Config --> DI
    Orchestrator[Execution Orchestrator] --> AdapterMgr
    Orchestrator --> Exec
    Orchestrator --> Events
    Exec --> Events
    Registry --> Health
    AdapterMgr --> Health
    Exec --> Meta
    Logging --> Exec
```

## Major Components

| Component | Responsibility | Key Requirements |
|---|---|---|
| Configuration | Resolve configuration from files, environment variables, and CLI overrides into one consistent, environment-aware, validated set of values | FR-001–003, FR-030, FR-034 |
| Logging | Provide one logging mechanism for every layer, with configurable verbosity and per-execution correlation | FR-004–006 |
| Plugin Discovery | Find and validate plugins/adapters once at startup against the plugin contract, without requiring Core changes | FR-007–009, FR-027–029, FR-042 |
| Dependency Injection | Resolve and hand components their declared dependencies; allow substitution without touching dependents | FR-010, FR-011 |
| Event Bus | Decoupled publish/subscribe messaging between components; tolerate zero subscribers | FR-012, FR-013 |
| Execution Context | Store and expose state/metadata of each automation run, isolate concurrent executions, hold the per-layer sub-scope and failure state that the Execution Orchestrator writes to and reads from | FR-014, FR-015, FR-038 |
| Service Registry | Register/look up shared services by identity; detect conflicting or missing registrations | FR-016–018 |
| Health Check | Report operational readiness of the Core and each registered service/subsystem individually | FR-019, FR-020 |
| AUT Abstraction | Register and isolate multiple Applications Under Test (UI, API, Mobile) independently | FR-032 |
| Capability & Metadata Registry | Expose framework version, registered plugins/adapters, supported layers/modes, and runtime capabilities | FR-036, FR-037 |
| Common Utilities | Shared, tool-agnostic helper functionality reused by every layer | FR-021 |
| **Adapter Manager** *(new)* | Manage discovered adapters' runtime lifecycle: activate/deactivate them, validate their readiness, expose their current status, and coordinate that lifecycle with Plugin Discovery | FR-007–009, FR-027–029, FR-042 |
| **Execution Orchestrator** *(new)* | Coordinate multi-layer execution: invoke adapters (via Adapter Manager) in the required execution order, coordinate lifecycle events across them, and maintain overall execution flow — delegating all state storage to Execution Context | FR-031, FR-033, FR-035, FR-039, FR-040 |

## Module Boundaries

Each capability area is an independent module exposing only its abstraction (port) publicly; internal implementation details are not exposed across module boundaries. Allowed dependency directions:

| Module | May depend on | Must NOT depend on |
|---|---|---|
| `configuration` | `common` | `plugins`, `di`, `events`, `execution`, `registry`, `health`, `aut` |
| `logging` | `common` | Any module that could create a circular dependency (e.g., `execution` depends on `logging`, not vice versa) |
| `plugins` | `configuration`, `common` | `di`, `registry`, `adapter_manager` (plugins are *discovered*, not managed or wired, by this module) |
| `adapter_manager` | `plugins` (descriptors, read-only), `common` | `di`, `registry`, `events`, `execution`, `orchestrator` (manages adapter lifecycle only, never wires dependencies or drives execution flow) |
| `di` | `plugins` (descriptors only), `common` | `events`, `execution`, `registry`, `adapter_manager` (DI wires them, but does not contain their logic) |
| `events` | `common` | `plugins`, `di`, `adapter_manager` |
| `execution` | `events`, `logging`, `common` | `plugins`, `di`, `adapter_manager`, `orchestrator` (execution context stores state; it does not orchestrate or resolve services) |
| `orchestrator` | `adapter_manager`, `execution`, `events`, `common` | `plugins`, `di`, `registry` (the orchestrator reaches adapters only through Adapter Manager, and state only through Execution Context, never directly) |
| `registry` | `common` | `plugins`, `di`, `execution`, `adapter_manager`, `orchestrator` |
| `health` | `registry`, `adapter_manager` (read-only status), `common` | `plugins`, `di`, `execution`, `orchestrator` |
| `aut` | `configuration`, `registry`, `common` | `plugins`, `di` |
| `metadata` | `plugins` (read-only descriptors), `registry` (read-only), `common` | Mutating access to any module |
| `common` | (nothing — leaf module) | Every other module |
| Bootstrap/composition root | All of the above | Nothing depends on it |

This table is the enforcement mechanism for SOLID's Dependency Inversion and Interface Segregation at the module level: no capability module reaches "sideways" into another capability module's internals, only into its published abstraction, and `common` remains a dependency-free leaf so it can be safely reused everywhere. The Adapter Manager and Execution Orchestrator are deliberately placed as thin coordination modules: Adapter Manager mediates between Plugin Discovery and everything that needs a *managed, running* adapter (DI, Health), and the Orchestrator mediates between adapters (via Adapter Manager) and state (via Execution Context) so neither Plugin Discovery nor Execution Context has to grow orchestration responsibilities of its own.

## Dependency Relationships

```mermaid
graph TD
    Common[common] 
    Config[configuration] --> Common
    Logging[logging] --> Common
    Plugins[plugins] --> Config
    Plugins --> Common
    AdapterMgr[adapter_manager] --> Plugins
    AdapterMgr --> Common
    DI[di] --> Plugins
    DI --> Common
    Events[events] --> Common
    Execution[execution] --> Events
    Execution --> Logging
    Execution --> Common
    Orchestrator[orchestrator] --> AdapterMgr
    Orchestrator --> Execution
    Orchestrator --> Events
    Orchestrator --> Common
    Registry[registry] --> Common
    Health[health] --> Registry
    Health --> AdapterMgr
    Health --> Common
    AUT[aut] --> Config
    AUT --> Registry
    AUT --> Common
    Metadata[metadata] --> Plugins
    Metadata --> Registry
    Metadata --> Common
    Bootstrap[bootstrap / composition root] --> Config
    Bootstrap --> Plugins
    Bootstrap --> AdapterMgr
    Bootstrap --> DI
    Bootstrap --> Registry
    Bootstrap --> Events
    Bootstrap --> Execution
    Bootstrap --> Orchestrator
    Bootstrap --> Health
    Bootstrap --> AUT
    Bootstrap --> Metadata
```

Key rules this graph enforces:

- **No cycles**: dependency arrows only ever point toward `common` or toward another module's abstraction; nothing points back out.
- **No module imports an adapter package**: adapters (outside this feature's scope) depend on `plugins`' published contract, never the reverse.
- **Adapter Manager sits strictly between Plugin Discovery and its consumers**: only `di` and `health` reach a *managed* adapter, and only through `adapter_manager` — never through `plugins` directly.
- **Execution Orchestrator never bypasses Execution Context or Adapter Manager**: it holds no state of its own and never resolves adapters directly, keeping it a pure coordination component.
- **Only the bootstrap/composition root sees the whole graph**: every capability module has the minimum visibility it needs, satisfying Interface Segregation.

## Technology Decisions

| Decision Area | Choice | Rationale |
|---|---|---|
| Language runtime | Python 3.11+ | Explicit in spec; 3.11+ gives stable `contextvars`/typing features useful for execution-context isolation without adding a dependency |
| Dependency injection | Small, framework-owned DI container (constructor/attribute-based wiring) rather than a third-party DI library | Keeps the Core dependency-free (no external package to audit/version) and lets the container's behavior be shaped exactly around plugin discovery + service registry semantics defined in the spec |
| Plugin discovery mechanism | Standard-library-based discovery (e.g., namespace/entry-point style scanning) resolved once at process startup | Matches the clarified requirement that discovery is startup-time-only (FR-042) and needs no third-party plugin framework |
| Event bus model | Synchronous, in-process publish/subscribe | The spec only requires decoupled notification with tolerance for zero subscribers (FR-012/013); a synchronous model is the simplest thing that satisfies this without introducing threading/async complexity at the Core level |
| Execution context isolation | Context-scoped (not global-singleton) state, one instance per execution, with nested per-layer sub-scopes | Directly satisfies the clarified concurrency (FR-038) and multi-layer scope (FR-039) decisions |
| Configuration precedence | Deterministic, explicit precedence order evaluated at resolution time: CLI overrides > environment variables > configuration files > defaults | Satisfies FR-034's determinism requirement using an ordering that matches common enterprise CLI/CI conventions (most specific, most recently supplied source wins) |
| Health check model | Pull-based, on-demand aggregation over each registered subsystem's own reporting function | Matches FR-019/020 without requiring a background scheduler/process inside the Core |
| Logging correlation | Execution-scoped correlation identifier attached to every log record, sourced from the execution context | Satisfies FR-006 without depending on any specific logging backend/framework |
| Distribution boundary | Framework Core assumes single-process/single-host; no network-transparent registry/event bus in the Core | Matches the clarified decision (FR-041); avoids pulling distributed-systems complexity into the Core prematurely |

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| DI container or plugin contract becomes overly generic ("framework-inside-a-framework") | Increases onboarding cost for adapter authors, undermines simplicity | Keep contracts minimal — only what FR-027/FR-028 require; validate against real adapter use cases before adding capability |
| Plugin contract changes after adapters exist | Breaking changes ripple into every automation layer | Version the plugin/service contracts explicitly; treat contract changes as a breaking-change class requiring a major version bump |
| Startup-only discovery (FR-042) is too rigid for future operational needs (e.g., CI wanting to add an adapter without a restart) | Limits operational flexibility later | Explicitly documented as an accepted trade-off in Clarifications/Assumptions; revisit only via a future spec change, not silently in implementation |
| Concurrent, isolated executions (FR-038) introduce subtle state-leak bugs (e.g., a service accidentally cached at module/global scope) | Test flakiness, cross-execution data leakage in a shared process | Enforce execution-scoped state through the execution context contract; add contract tests that explicitly run two executions concurrently and assert isolation |
| Config precedence rules (FR-034) are ambiguous to adapter authors | Inconsistent environment behavior across layers | Document precedence order once in the configuration contract; require all layers to consume configuration only through the Core's resolved profile, never read raw sources directly |
| "Tool-agnostic" boundary erodes over time (a convenience import of a tool-specific package creeps into the Core) | Violates FR-022/FR-023, blocks reuse across layers | Treat this as a Core dependency policy: the Core's dependency list (Technical Context) is the enforcement point; any addition beyond the standard library requires a spec/plan amendment |
| Distributed execution needs (e.g., Performance load generation) get pushed into the Core "just this once" | Reintroduces the complexity explicitly deferred by FR-041 | Keep the distribution boundary an explicit, named architectural decision (see Technology Decisions) so it is visible and must be consciously overturned, not silently bypassed |

## Design Rationale

- **Why hexagonal/ports-and-adapters**: It is the most direct way to satisfy four requirements simultaneously — tool-agnostic (FR-022/023), extensible for future adapters (FR-024), reusable unmodified across layers (FR-026), and SOLID (FR-025). The dependency arrow always points inward, so adding or changing an adapter can never force a Core change, and the Core can never accidentally acquire an adapter-specific dependency.
- **Why one subpackage per capability area**: Directly maps to Single Responsibility — each of the nine spec-mandated capabilities (configuration, logging, plugin discovery, DI, event bus, execution context, service registry, health check, common utilities) is independently understandable, testable, and replaceable, which is also what the spec's independently-testable user stories (P1–P5) require.
- **Why a framework-owned DI container instead of a third-party one**: Adding a third-party DI dependency would itself be a "primary dependency" the platform has to standardize on for its entire lifetime; a minimal, purpose-built container avoids that lock-in and keeps the dependency count at zero, which is easier to defend against tool-agnosticism drift over time.
- **Why execution context is contextvar/scope-based rather than a global object**: This is the only design that satisfies both FR-014/015 (context must be shared and accessible within one run) and FR-038 (concurrent executions must be isolated) without requiring adapters to pass context objects around manually — it also directly enables FR-039's parent/sub-scope nesting for combined multi-layer executions.
- **Why configuration precedence is fixed and explicit rather than adapter-configurable**: FR-034 requires determinism — "the same inputs always resolve to the same value." Making precedence itself configurable per-adapter would reintroduce non-determinism at exactly the layer meant to eliminate it.
- **Why health checks are pull-based rather than a background monitor**: The spec's requirement (FR-019/020) is about querying readiness, not continuous alerting; a pull-based model keeps the Core free of background threads/schedulers, which is safer for the single-process/single-host, tool-agnostic mandate.
- **Why the capability/metadata registry (FR-036/037) is read-only from other modules' perspective**: It exists purely to answer "what's available," which should never be able to mutate plugin, registry, or execution state — keeping it read-only avoids a hidden coupling path that would violate the module boundary table above.

## Complexity Tracking

> No entries — the Constitution Check identified no violations requiring justification.
