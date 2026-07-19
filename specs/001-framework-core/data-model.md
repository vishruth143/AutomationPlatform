# Phase 1 Data Model: Unified Automation Platform Framework Core

**Input**: [spec.md](./spec.md) Key Entities, informed by [research.md](./research.md) decisions

**Purpose**: Formalize the entities the Framework Core must model, their attributes, relationships, and lifecycle — conceptually, with no implementation code.

## Entity Overview

```mermaid
erDiagram
    CONFIGURATION_PROFILE ||--o{ EXECUTION_CONTEXT : "resolved into"
    PLUGIN_ADAPTER_DESCRIPTOR ||--o{ SERVICE_REGISTRATION : "may register"
    APPLICATION_UNDER_TEST ||--o{ TEST_ASSET : "targeted by"
    EXECUTION_CONTEXT ||--o{ EXECUTION_CONTEXT : "parent / layer sub-scope"
    EXECUTION_CONTEXT ||--o{ EVENT : "scopes"
    EXECUTION_CONTEXT ||--o{ TEST_ASSET : "executes"
    SERVICE_REGISTRATION ||--o{ HEALTH_REPORT : "assessed by"
    PLUGIN_ADAPTER_DESCRIPTOR ||--o{ HEALTH_REPORT : "assessed by"
```

## Entities

### Configuration Profile

The resolved set of configuration values applicable to a given environment and execution.

| Attribute | Description |
|---|---|
| Environment identity | Which environment this profile resolves for (e.g., local, CI, staging) |
| Resolved values | The final, deterministic key/value set after applying precedence (CLI > env vars > files > defaults, per research.md §6) |
| Source provenance (per value) | Which source each value ultimately came from, for diagnostics |
| Validation status | Whether all required values were present (FR-003) |

**Relationships**: Consumed by an Execution Context at execution start; referenced (read-only) by the AUT abstraction and adapters.

**Lifecycle**: Resolved once per execution start; immutable for the duration of that execution.

### Plugin/Adapter Descriptor

Metadata describing a discoverable plugin, produced by Plugin Discovery.

| Attribute | Description |
|---|---|
| Identity | Unique name/identifier of the plugin/adapter |
| Automation layer / capability served | e.g., UI, API, Mobile, Performance, or a future layer |
| Contract conformance status | Whether it satisfies the required plugin contract (FR-028) |
| Readiness status | Loaded / failed-to-load, with failure reason if applicable (FR-009) |
| Activation state | Active / inactive, owned and transitioned by the Adapter Manager (not by Plugin Discovery itself) |

**Relationships**: Produced once at startup by Plugin Discovery; ownership of its activation state and readiness validation passes to the Adapter Manager immediately after discovery; consumed by the DI container to wire the adapter's declared dependencies; surfaced read-only by the Capability & Metadata Registry and by Health Check.

**Lifecycle**: Created once during startup discovery; immutable identity/contract-conformance for the process lifetime (no hot-reload, per FR-042); activation state may transition (active ↔ inactive) under the Adapter Manager during that lifetime.

### Application Under Test (AUT)

Represents a registered target application (UI, API, or Mobile) that automation is executed against, independently of other registered AUTs (FR-032).

| Attribute | Description |
|---|---|
| Identity | Unique name/identifier of the AUT |
| Type/category | Which kind of application it represents (UI / API / Mobile) — informational only, not tool-specific |
| Associated configuration | The subset of the Configuration Profile scoped to this AUT |
| Isolation boundary | Guarantee that this AUT's configuration/state cannot affect another AUT's |

**Relationships**: Referenced by Test Assets that target it; scoped within an Execution Context.

**Lifecycle**: Registered before or at execution start; independent of other AUT registrations.

### Execution Context

The state and identifying metadata associated with a single, in-progress automation run; isolated from other concurrent executions; structured as one parent context with nested per-layer sub-scopes for combined multi-layer runs (FR-038, FR-039).

| Attribute | Description |
|---|---|
| Execution identity | Unique identifier correlating all activity in this run (FR-006, SC-006) |
| Lifecycle stage | Current stage per the common execution lifecycle, written by the Execution Orchestrator as it drives the run (initialization / execution / teardown-reporting, FR-031) |
| Parent/sub-scope structure | One parent context for the run; one sub-scope per participating automation layer when the execution combines layers (FR-039) |
| Isolation identity | Distinguishes this execution's state from any other concurrently running execution (FR-038) |
| Failure state (per sub-scope) | Independent success/failure status per layer sub-scope (FR-040) |

**Relationships**: Written to and read from by the Execution Orchestrator, which delegates all state storage here rather than holding state itself; scopes all Events published during the run; scopes which Test Assets are executed; read by Logging for correlation; read by Health Check indirectly through Registry state.

**Lifecycle**: Created at execution start (initialization stage); active during execution; finalized at teardown/reporting stage. Multiple instances may exist concurrently within one process, each fully isolated.

### Event

A notification published by one component and consumed by zero or more subscribed components (FR-012, FR-013).

| Attribute | Description |
|---|---|
| Event type | The category/kind of occurrence being announced |
| Payload | Information associated with the occurrence |
| Originating execution | The Execution Context (and sub-scope, if applicable) the event was published within |

**Relationships**: Published within the scope of an Execution Context; delivered to zero or more subscribers without either side knowing the other directly.

**Lifecycle**: Transient — exists only at the moment of publication/delivery; not persisted by the Core.

### Service Registration

An entry in the Service Registry associating a service identity with the component that provides it (FR-016–018).

| Attribute | Description |
|---|---|
| Service identity | The identity under which the service is looked up |
| Provider | The component instance/factory providing the service |
| Registration status | Active, or flagged-conflicting if a second registration under the same identity was attempted (FR-017) |

**Relationships**: Looked up by components via the DI container or directly by identity; assessed individually by Health Check.

**Lifecycle**: Registered during startup wiring (typically); persists for the life of the process unless explicitly superseded (conflict-checked, never silently overwritten).

### Health Report

The outcome of a health check, including overall status and the status of each individually assessed subsystem or service (FR-019, FR-020).

| Attribute | Description |
|---|---|
| Overall status | Aggregate healthy/unhealthy status |
| Per-subsystem status | Individual status for each assessed Service Registration / Plugin Adapter Descriptor, including which one is unhealthy when applicable |
| Timestamp | When the check was performed |

**Relationships**: Derived on-demand from the current state of Service Registrations and Plugin/Adapter Descriptors; not itself a persisted entity.

**Lifecycle**: Produced fresh on each health check request (pull-based, per research.md §7); not cached as authoritative state.

### Test Asset

An executable automation artifact that can be executed by the Framework Core through a registered adapter (e.g., UI test suites, API test collections, mobile test packages, performance scenarios), treated uniformly regardless of automation technology.

| Attribute | Description |
|---|---|
| Identity | Unique identifier/name of the asset |
| Target AUT | The Application Under Test it exercises |
| Owning adapter/layer | Which registered adapter is responsible for executing it |

**Relationships**: Targets an AUT; executed within an Execution Context (or a layer sub-scope of one).

**Lifecycle**: Referenced/executed within the scope of a single Execution Context; the Core treats its internal structure as opaque and delegates actual execution to the owning adapter.

## Cross-Entity Invariants

- No two concurrently active Execution Contexts may share mutable state (FR-038) — enforced structurally, not just by convention.
- A Service Registration identity is unique; a second registration attempt under the same identity must be flagged, never silently replace the first (FR-017).
- A Plugin/Adapter Descriptor's contract-conformance failure must never prevent other valid descriptors from being discovered/used (FR-009).
- Within one combined execution, a failure recorded in one layer's sub-scope must not alter the failure state of another layer's sub-scope (FR-040).
