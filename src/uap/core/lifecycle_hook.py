from abc import ABC, abstractmethod


class LifecycleHook(ABC):
    """Lets a plugin participate in the framework's startup, execution, and
    shutdown stages (FR-035).

    Defined in `core` (plan.md's `common`, dependency-free leaf module —
    see the naming note in README/tasks.md) rather than in `plugins`,
    because both plugin authors and the Execution Orchestrator must
    reference this contract, and plan.md's module boundaries forbid
    `orchestrator` from depending on `plugins` directly. `core`/`common` is
    the one shared leaf every module may depend on.
    """

    @abstractmethod
    def on_startup(self) -> None:
        """Called once before any execution begins."""
        ...

    @abstractmethod
    def on_execution(self) -> None:
        """Called once as an execution's execution stage begins."""
        ...

    @abstractmethod
    def on_shutdown(self) -> None:
        """Called once after an execution's teardown/reporting stage is reached."""
        ...
