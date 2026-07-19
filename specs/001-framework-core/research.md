# Phase 0 Research: Unified Automation Platform Framework Core

**Input**: [plan.md](./plan.md) Technical Context and Technology Decisions

**Purpose**: Resolve every open technology/architecture question implied by the spec and plan before Phase 1 design. No `NEEDS CLARIFICATION` markers remain in `plan.md`'s Technical Context; this document records the decision, rationale, and alternatives considered for each.

## 1. Language & runtime baseline

- **Decision**: Python 3.11+.
- **Rationale**: Explicitly mandated by the spec ("Python-based Unified Automation Platform"). 3.11+ provides mature `contextvars` behavior needed for execution-context isolation (FR-038) without any external dependency.
- **Alternatives considered**: Pinning to an older Python (3.8/3.9) was rejected — weaker `contextvars`/typing ergonomics would push the Core toward third-party helper packages, risking the zero-dependency goal.

## 2. Dependency injection approach

- **Decision**: A small, Core-owned DI container performing constructor/attribute-based wiring, driven by descriptors produced by plugin discovery.
- **Rationale**: Satisfies FR-010/FR-011 (declare dependencies, substitute them) without adding a primary dependency the whole platform would be locked into. A purpose-built container can be scoped exactly to "resolve declared dependencies + support substitution," which is all the spec requires — nothing more.
- **Alternatives considered**:
  - Third-party DI frameworks (e.g., general-purpose IoC containers) — rejected: adds a primary dependency, increases audit/versioning surface, and typically brings features (e.g., AOP, complex lifecycle scopes) the spec does not ask for.
  - No DI at all (manual wiring in the bootstrap layer only) — rejected: does not satisfy FR-011 (substitution without altering dependents) at any meaningful scale once multiple adapters are involved.

## 3. Plugin/adapter discovery mechanism

- **Decision**: Standard-library-based discovery (e.g., namespace-package or entry-point-style scanning) executed once during startup/initialization.
- **Rationale**: Directly matches the clarified decision that discovery happens once at startup and that adding a plugin at runtime requires a restart (FR-042). Avoids a third-party plugin-management dependency.
- **Alternatives considered**:
  - File-system directory scanning at every execution start — rejected as unnecessarily repetitive; a single startup-time discovery pass is sufficient and cheaper.
  - Dynamic/hot-reload discovery (watch for new plugins while running) — rejected: explicitly out of scope per the FR-042 clarification; would also complicate the concurrency/isolation model (FR-038) by allowing state changes mid-execution.

## 4. Event bus delivery model

- **Decision**: Synchronous, in-process publish/subscribe.
- **Rationale**: FR-012/FR-013 require decoupled notification and graceful no-subscriber handling — nothing in the spec requires asynchronous, cross-process, or durable delivery. Synchronous in-process delivery is the simplest design that fully satisfies the requirement.
- **Alternatives considered**:
  - Asynchronous/queued delivery (e.g., background dispatch thread) — rejected for this feature: adds concurrency complexity (ordering, backpressure) not required by any FR, and works against the single-process simplicity goal (FR-041).
  - Cross-process/broker-based event bus — rejected: conflicts with the single-process/single-host clarification (FR-041); would also introduce a runtime dependency.

## 5. Execution context & concurrency isolation

- **Decision**: Context-scoped state (one instance per execution, not a global singleton), with nested per-layer sub-scopes for combined multi-layer executions.
- **Rationale**: The only design that simultaneously satisfies FR-014/015 (context is shared and accessible within one run), FR-038 (concurrent executions must be isolated from each other), and FR-039 (a combined execution has one parent context with per-layer sub-scopes).
- **Alternatives considered**:
  - Single global execution context object — rejected outright: cannot satisfy FR-038 (no isolation between concurrent executions).
  - Fully independent, uncorrelated contexts per layer within a combined execution — rejected per the Q2 clarification answer (Option A was chosen over Option B), since it would break SC-006's cross-layer correlation goal.

## 6. Configuration precedence model

- **Decision**: Deterministic, fixed precedence order: command-line overrides > environment variables > configuration files > built-in defaults.
- **Rationale**: FR-034 requires that "the same set of inputs always resolves to the same value." A fixed, most-specific-wins order is a common, well-understood enterprise CLI/CI convention and requires no adapter-level configuration of its own (which would reintroduce non-determinism).
- **Alternatives considered**:
  - Adapter-configurable precedence — rejected: undermines the determinism FR-034 exists to guarantee.
  - Files > environment variables > CLI (reverse order) — rejected: contradicts the common expectation that the most explicit, most recently supplied override (CLI) should win, which is what operators and CI pipelines expect when troubleshooting.

## 7. Health check model

- **Decision**: Pull-based, on-demand aggregation across each registered subsystem's own reporting function.
- **Rationale**: FR-019/FR-020 describe a mechanism to "verify" readiness and identify which subsystem is unhealthy — a query/response model, not continuous alerting. Pull-based avoids introducing background threads/schedulers into the Core.
- **Alternatives considered**:
  - Push-based/continuous background monitoring — rejected: adds a background execution concern to the Core that the spec does not request, and complicates the single-process simplicity goal.

## 8. Logging correlation mechanism

- **Decision**: An execution-scoped correlation identifier, sourced from the execution context, attached to every log record produced during that execution.
- **Rationale**: Satisfies FR-006 (correlate log entries with their execution) and SC-006 (100% of activity traceable to its run) without depending on any specific logging backend or format.
- **Alternatives considered**:
  - Manual correlation ID passing by each adapter — rejected: pushes a cross-cutting concern onto every adapter author, violating the "reusable, consistent across layers" goal (FR-004, SC-002).

## 9. Distribution / multi-host boundary

- **Decision**: The Framework Core assumes single-process, single-host execution only; the Service Registry, Event Bus, and Execution Context are in-process constructs with no network-transparency requirement.
- **Rationale**: Matches the Q4 clarification (Option A): distributed/multi-host coordination — most relevant to the future Performance layer — is explicitly the responsibility of that layer's adapter, not the Core.
- **Alternatives considered**:
  - Network-transparent registry/event bus in the Core — rejected per the clarification; would add distributed-systems complexity (serialization, network failure handling, discovery-over-network) disproportionate to what the Core itself needs to guarantee.

## Summary of resolved unknowns

All Technical Context fields in [plan.md](./plan.md) are resolved; no `NEEDS CLARIFICATION` markers remain.
