from enum import Enum


class LifecycleStage(Enum):
    """The common execution lifecycle stages an execution context moves through."""

    INITIALIZATION = "initialization"
    EXECUTION = "execution"
    TEARDOWN_REPORTING = "teardown_reporting"
