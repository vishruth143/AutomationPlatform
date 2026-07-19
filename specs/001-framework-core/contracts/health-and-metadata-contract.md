# Contract: Health & Capability Metadata Contract

**Related requirements**: FR-019, FR-020, FR-036, FR-037

## Purpose

Defines how the operational readiness of the Framework Core is verified, and how consumers discover what the framework currently supports (plugins, adapters, layers, execution modes, version).

## Health Check Contract

- **Obligation (subsystem)**: Any registered service/subsystem that wants to be included in health evaluation must expose its own readiness status on request (pull-based, per research.md §7).
- **Guarantee (Core)**: A health check request returns an overall status plus the status of each individually assessed subsystem or service (FR-019, FR-020) — never only an aggregate pass/fail with no attribution.
- **Guarantee (Core)**: A single unhealthy subsystem is identified specifically, without masking the health of unrelated subsystems.

## Capability & Metadata Contract

- **Guarantee (Core)**: Consumers can query, at runtime, which adapters and plugins are currently registered, which automation layers and execution modes are supported, and general framework capabilities (FR-036).
- **Guarantee (Core)**: Consumers can query framework version, registered plugins, registered adapters, supported automation layers, and runtime environment information (FR-037).
- **Read-only**: Both the health check and capability/metadata queries are read-only — querying them must never mutate registry, plugin, or execution state (see plan.md Module Boundaries).

## Out of Scope for This Contract

- Continuous/background health monitoring — the Core provides on-demand checks only (research.md §7).
- Any tool-specific readiness semantics (e.g., a specific browser or device farm's health) — that belongs entirely to the relevant adapter, surfaced through this contract only as a named subsystem's status.
