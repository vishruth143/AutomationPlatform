# Contract: Plugin / Adapter Contract

**Related requirements**: FR-007, FR-008, FR-009, FR-027, FR-028, FR-029, FR-042

## Purpose

Defines what any UI, API, Mobile, Performance, or future adapter must satisfy to be discovered and used by the Framework Core, without the Core ever depending on that adapter directly.

## Contract Obligations (adapter → Core)

1. **Identity**: Expose a unique identity so the Capability & Metadata Registry can distinguish it from other adapters.
2. **Layer/capability declaration**: Declare which automation layer or capability it serves (e.g., UI, API, Mobile, Performance, or a future category), used purely as descriptive metadata by the Core.
3. **Dependency declarations**: Declare any dependencies it needs from the Core (e.g., configuration, logging, service lookups) in a form the DI container can resolve — the adapter must not construct these dependencies itself.
4. **Lifecycle participation**: Implement the lifecycle hook points it needs (startup / execution / shutdown) per the Execution & Lifecycle Contract, without assuming a specific invocation order beyond what that contract guarantees.
5. **No reverse dependency**: Must not require the Core to import or have compile-time/runtime knowledge of the adapter's implementation module.

## Contract Guarantees (Core → adapter)

1. Discovery happens exactly once, at startup/initialization (FR-042); the Core will not attempt to discover new adapters mid-run.
2. A conforming adapter becomes available for use without any change to Core code (FR-008, FR-027).
3. If an adapter fails to load or does not satisfy this contract, the Core reports the specific failure and continues making all other valid adapters available (FR-009) — one bad adapter cannot block the rest.
4. Multiple adapters serving the same or different layers can coexist and be loaded independently (supports FR-029's plug-and-play multi-AUT model).

## Out of Scope for This Contract

- The internal implementation of any adapter (tool choice, execution engine, etc.) — explicitly the adapter's own concern, never constrained by the Core beyond this contract.
- Hot-reloading or runtime addition of adapters — explicitly excluded per FR-042 and the Clarifications.

## Verification Approach (conceptual — no code)

- A conformance check confirms an adapter exposes identity, layer declaration, dependency declarations, and lifecycle hook points before it is marked "ready."
- A non-conforming or failing adapter is marked with a discoverable failure reason, and discovery of all other adapters proceeds unaffected.
