from dataclasses import dataclass, field


@dataclass(frozen=True)
class SubsystemStatus:
    """The health outcome for one individually assessed subsystem or service (FR-020)."""

    name: str
    healthy: bool
    detail: str | None = None


@dataclass(frozen=True)
class HealthReport:
    """The outcome of a health check: an overall status plus each subsystem's
    individually attributed status (FR-019, FR-020)."""

    healthy: bool
    subsystems: list[SubsystemStatus] = field(default_factory=list)
