from uap.core.lifecycle_hook import LifecycleHook


class _RecordingHook(LifecycleHook):
    def __init__(self) -> None:
        self.calls: list[str] = []

    def on_startup(self) -> None:
        self.calls.append("startup")

    def on_execution(self) -> None:
        self.calls.append("execution")

    def on_shutdown(self) -> None:
        self.calls.append("shutdown")


def test_hook_records_each_stage_call_in_order() -> None:
    hook = _RecordingHook()

    hook.on_startup()
    hook.on_execution()
    hook.on_shutdown()

    assert hook.calls == ["startup", "execution", "shutdown"]
