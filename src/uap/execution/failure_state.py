from enum import Enum


class FailureState(Enum):
    """Independent success/failure status tracked per layer sub-scope (FR-040)."""

    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
