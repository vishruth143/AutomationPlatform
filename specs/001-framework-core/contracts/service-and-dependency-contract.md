# Contract: Service & Dependency Contract

**Related requirements**: FR-010, FR-011, FR-016, FR-017, FR-018

## Purpose

Defines how components declare and receive dependencies (Dependency Injection), and how shared services are published and located (Service Registry), without either side needing to know the other's concrete implementation.

## Contract Obligations (component → Core)

1. **Dependency declaration**: A component must declare what it depends on (by identity/abstraction), not how to construct it.
2. **Service registration**: A component/adapter offering a shared service must register it under a single, unique identity.
3. **No direct construction of dependencies**: A component must not construct or locate its dependencies by any means other than what the Core provides.

## Contract Guarantees (Core → component)

1. **Resolution**: Any declared dependency is resolved and provided to the component without the component constructing it directly (FR-010).
2. **Substitutability**: A dependency can be substituted or reconfigured (e.g., for testing, or an alternate adapter) without altering the logic of components that depend on it (FR-011).
3. **Lookup by identity**: Any automation layer or plugin can look up a registered service by its identity and receive the registered provider (FR-016).
4. **Conflict detection**: If a second registration is attempted under an identity that is already registered, the Core flags the conflict rather than silently replacing the original (FR-017).
5. **Missing-service errors**: A lookup for an identity that was never registered produces a clear, specific error rather than a silent failure or generic exception (FR-018).

## Interaction Sequence (conceptual)

1. Plugin Discovery produces adapter descriptors.
2. The DI container reads each descriptor's declared dependencies.
3. The DI container resolves each dependency, either from another component or from the Service Registry.
4. Adapters/components that expose shared services register them in the Service Registry under a unique identity.
5. Any later lookup (by any layer) resolves through the same registry, with conflicts and missing-service conditions surfaced explicitly.

## Out of Scope for This Contract

- The specific wiring algorithm/data structure used internally by the DI container (implementation detail).
- Any tool-specific service types — this contract is agnostic to what a "service" represents beyond its identity and provider.
