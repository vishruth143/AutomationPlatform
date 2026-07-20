from uap.contracts.logger import Logger
from uap.execution.current import current_execution


def get_correlated_logger(logger: Logger) -> Logger:
    """Return `logger` bound with the current execution's correlation id (FR-006).

    This lives in `execution/` rather than `logging/` because `logging` must
    stay dependency-free (it may only depend on `common`, per plan.md's module
    boundaries) — `execution` is the module allowed to depend on `logging`,
    not the other way around.

    Raises `NoActiveExecutionError` (propagated from `current_execution()`) if
    no execution context is currently bound.
    """
    return logger.bind(correlation_id=current_execution().execution_id)
