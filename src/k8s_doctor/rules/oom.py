from typing import Any

from k8s_doctor.models import Finding, Severity
from k8s_doctor.rules.common import container_name, exit_evidence, restart_evidence, statuses, terminated


def check(pod: dict[str, Any]) -> list[Finding]:
    results = []
    for _, item in statuses(pod):
        for previous in (False, True):
            state = terminated(item, previous=previous)
            if state.get("reason") != "OOMKilled":
                continue
            label = "Previous" if previous else "Current"
            results.append(Finding(
                issue="OOMKilled", severity=Severity.HIGH, container=container_name(item),
                evidence=(f"{label} termination reason: OOMKilled",) + exit_evidence(item, previous=previous) + restart_evidence(item),
                possible_causes=("Container memory limit exceeded", "Memory usage spike or sustained growth"),
                recommendations=("Inspect container memory limits and historical usage.", "Check application memory behavior and previous logs."),
            ))
    return results
