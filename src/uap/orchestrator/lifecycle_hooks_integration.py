from collections.abc import Iterable

from uap.core.lifecycle_hook import LifecycleHook


def invoke_startup_hooks(hooks: Iterable[LifecycleHook]) -> None:
    """Call `on_startup()` on every hook, in order."""
    for hook in hooks:
        hook.on_startup()


def invoke_execution_hooks(hooks: Iterable[LifecycleHook]) -> None:
    """Call `on_execution()` on every hook, in order."""
    for hook in hooks:
        hook.on_execution()


def invoke_shutdown_hooks(hooks: Iterable[LifecycleHook]) -> None:
    """Call `on_shutdown()` on every hook, in order."""
    for hook in hooks:
        hook.on_shutdown()
