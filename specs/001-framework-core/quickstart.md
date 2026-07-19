# Quickstart: Validating the Framework Core Architecture

**Input**: [spec.md](./spec.md) User Scenarios & Acceptance Scenarios, [data-model.md](./data-model.md), [contracts/](./contracts/)

**Purpose**: A conceptual, architecture-level validation guide — confirms the design satisfies the spec's independently-testable user stories. This is not an implementation guide; no code is included here (see the future `tasks.md` and implementation phase for that).

## Prerequisites

- The Framework Core's nine capability modules exist as described in [plan.md](./plan.md) Project Structure.
- At least one sample plugin/adapter is available that conforms to the [Plugin/Adapter Contract](./contracts/plugin-adapter-contract.md), for exercising discovery end to end.
- At least one sample service provider is available, for exercising the [Service & Dependency Contract](./contracts/service-and-dependency-contract.md).

## Validation Scenarios (mapped to spec User Stories)

### 1. Configuration & Logging (User Story 1, P1)

1. Provide configuration values through more than one source (e.g., a file and an environment variable) for the same environment.
2. Request the resolved Configuration Profile and confirm exactly one consistent value is returned per key, following the precedence order in [research.md](./research.md) §6.
3. Omit a required configuration value and confirm the framework reports a clear error before any execution activity begins (FR-003).
4. Start an execution and emit log entries from two different (simulated) automation layers; confirm both entries carry the same execution correlation identifier (FR-006).

**Expected outcome**: Single resolved configuration set; fail-fast on missing required values; correlated logs across layers.

### 2. Plugin & Adapter Discovery (User Story 2, P2)

1. Register a sample plugin that conforms to the [Plugin/Adapter Contract](./contracts/plugin-adapter-contract.md) and trigger startup discovery.
2. Confirm the plugin becomes available without any change to Core code.
3. Introduce a second, non-conforming plugin and re-run discovery; confirm the framework reports the specific failure while the first (valid) plugin remains available.
4. Confirm no plugins existing for a given layer does not prevent discovery from completing normally.

**Expected outcome**: Valid plugins are usable; invalid plugins fail in isolation; discovery is resilient.

### 3. Dependency Injection & Service Registry (User Story 3, P3)

1. Register a sample service under a unique identity.
2. Declare a dependency on that service from a sample component and confirm the component receives a working instance without constructing it directly (FR-010).
3. Attempt a second registration under the same identity and confirm the conflict is flagged rather than silently overwritten (FR-017).
4. Request a lookup for an identity that was never registered and confirm a clear, specific error is returned (FR-018).

**Expected outcome**: Dependencies resolved transparently; registration conflicts and missing lookups are surfaced, never silent.

### 4. Execution Context & Event Bus (User Story 4, P4)

1. Start an execution and confirm a parent Execution Context is created with a correlation identity (FR-014).
2. Start a second, concurrent execution and confirm its context is fully isolated from the first (FR-038).
3. Configure a combined execution spanning more than one automation layer and confirm one parent context exists with a nested sub-scope per layer (FR-039).
4. Force a failure in one layer's sub-scope during a combined execution and confirm the other layer(s) continue and report independently (FR-040).
5. Publish a sample event with an active subscriber and confirm delivery; publish an event with no subscribers and confirm no error occurs (FR-012, FR-013).

**Expected outcome**: Isolated, correlated execution contexts; per-layer failure isolation; resilient event delivery.

### 5. Health Check (User Story 5, P5)

1. Request a health check with all registered services healthy; confirm an overall healthy status is returned (FR-019).
2. Simulate one registered service becoming unavailable and request a health check again; confirm the report identifies that specific service as unhealthy while other subsystems are reported independently (FR-020).

**Expected outcome**: Health reports are specific and attributable, never only an undifferentiated aggregate.

## Cross-Cutting Checks (Constraints)

- **Dependency audit**: Confirm the Core's dependency manifest contains no reference to Playwright, Selenium, Appium, Locust, httpx, or any other tool-specific automation library (FR-022, SC-005).
- **Reuse check**: Confirm the same Core build/package is referenced, unmodified, by sample stand-ins for the UI, API, Mobile, and Performance layers (FR-026).
- **Capability discovery**: Query the Capability & Metadata Registry and confirm it lists the registered plugins/adapters, supported layers, supported execution modes, and framework version (FR-036, FR-037).

## Out of Scope for This Guide

- Performance/load benchmarking of the Core itself (no numeric SLA is defined at this layer; see plan.md Technical Context).
- Validation of any specific adapter's internal behavior — adapters are validated by their own future specs/plans.
