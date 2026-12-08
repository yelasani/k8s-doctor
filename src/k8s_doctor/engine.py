"""Compose pure diagnostic rules into a report."""

from typing import Any, Callable

from k8s_doctor.models import Finding, Report
from k8s_doctor.rules import crashloop, image_pull, oom, pending, startup

Rule = Callable[[dict[str, Any]], list[Finding]]
RULES: tuple[Rule, ...] = (
    crashloop.check, oom.check, image_pull.check, pending.check, startup.check,
)


def diagnose(pod: dict[str, Any]) -> Report:
    metadata = pod["metadata"]
    findings = tuple(finding for rule in RULES for finding in rule(pod))
    return Report(
        pod_name=metadata["name"],
        namespace=metadata.get("namespace") or "default",
        findings=findings,
    )
