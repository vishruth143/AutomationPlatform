# Contract: Event & Execution Lifecycle Contract

**Related requirements**: FR-012, FR-013, FR-014, FR-015, FR-031, FR-033, FR-035, FR-038, FR-039, FR-040

## Purpose

Defines how components publish/subscribe to events, how the execution context is scoped and shared, and how plugins participate in the framework's startup/execution/shutdown lifecycle.

## Event Bus Obligations & Guarantees

- **Obligation (publisher)**: Publish an event with a type and payload, scoped to the current Execution Context (and layer sub-scope, if applicable).
- **Obligation (subscriber)**: Subscribe to a specific event type without requiring knowledge of the publisher's identity or implementation.
- **Guarantee**: Every currently subscribed listener for a published event type is notified (FR-012, FR-013).
- **Guarantee**: Publishing an event with no subscribers does not raise an error or otherwise disrupt normal operation (FR-013).

## Execution Context Obligations & Guarantees

- **Guarantee**: One parent Execution Context exists per execution, capturing state and identifying metadata (FR-014), accessible to all participating components/layers (FR-015).
- **Guarantee**: When an execution combines multiple automation layers (FR-033), one shared parent context exists with a nested sub-scope per participating layer (FR-039), enabling cross-layer correlation.
- **Guarantee**: Concurrent executions within the same process are isolated from one another — no shared mutable state leaks across execution boundaries (FR-038).
- **Guarantee**: A failure recorded in one layer's sub-scope is reported independently and does not abort sibling layer sub-scopes within the same combined execution (FR-040).

## Lifecycle Hook Obligations & Guarantees

- **Guarantee**: The Core defines a common execution lifecycle with distinct startup, execution, and shutdown/teardown-reporting stages (FR-031), applied consistently across all automation layers.
- **Obligation (plugin/adapter)**: A plugin may register interest in one or more lifecycle stages (FR-035) without needing to know about other plugins registered for the same stage.
- **Guarantee**: All registered lifecycle participants for a given stage are invoked as part of that stage before the framework proceeds to the next stage.

## Interaction Sequence (conceptual)

1. **Startup stage**: Configuration resolved → plugins discovered → dependencies wired → services registered → startup lifecycle hooks invoked.
2. **Execution stage**: Execution Context created (with per-layer sub-scopes if combined) → Test Assets executed against their AUT → events published/consumed as significant occurrences happen → per-layer failures isolated and recorded.
3. **Shutdown/teardown-reporting stage**: Shutdown lifecycle hooks invoked → final Health Report and execution results made available → Execution Context finalized.

## Out of Scope for This Contract

- Whether event delivery is synchronous or asynchronous under the hood (see research.md §4 for the decision) — this contract only guarantees delivery-to-all-subscribers and no-subscriber tolerance, not a specific dispatch mechanism.
- Cross-process or distributed event delivery — explicitly out of scope per FR-041.
