"""Presentation-independent diagnostic contracts."""

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    HIGH = "HIGH"


@dataclass(frozen=True)
class Finding:
    issue: str
    severity: Severity
    evidence: tuple[str, ...]
    possible_causes: tuple[str, ...]
    recommendations: tuple[str, ...]
    container: str | None = None


@dataclass(frozen=True)
class Report:
    pod_name: str
    namespace: str
    findings: tuple[Finding, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
