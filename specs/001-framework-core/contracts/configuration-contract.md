# Contract: Configuration Contract

**Related requirements**: FR-001, FR-002, FR-003, FR-030, FR-034

## Purpose

Defines how any automation layer or adapter obtains configuration, and the guarantees the Core makes about how that configuration is resolved.

## Contract Obligations (consumer → Core)

1. A layer/adapter must obtain configuration only through the Core's resolved Configuration Profile — it must not read raw configuration files, environment variables, or CLI arguments directly.
2. A layer/adapter must declare which configuration values it requires so the Core can validate their presence before execution begins.

## Contract Guarantees (Core → consumer)

1. **Single resolved source of truth**: Configuration from multiple sources (files, environment variables, command-line overrides) is resolved into one consistent set of values (FR-001).
2. **Deterministic precedence**: When the same value is supplied by more than one source, resolution always follows the same precedence order, so identical inputs always produce identical resolved output (FR-034; see research.md §6 for the specific order).
3. **Environment awareness**: Configuration can vary by execution environment (e.g., local, CI, staging) without requiring any change to layer/adapter code (FR-002, FR-030).
4. **Fail-fast validation**: If a required configuration value is missing, the Core reports a clear, specific error before automation execution begins — never a silent failure or a failure discovered mid-run (FR-003).

## Out of Scope for This Contract

- The specific file format(s) or environment-variable naming convention used for configuration sources (implementation detail, not an architectural concern for this Core).
- Secrets management/encryption — not called out as a requirement in the spec; would be addressed as a future amendment if needed.
