from typing import Any

from k8s_doctor.models import Finding, Severity
from k8s_doctor.rules.common import container_name, exit_evidence, restart_evidence, statuses, waiting


def check(pod: dict[str, Any]) -> list[Finding]:
    results = []
    for _, item in statuses(pod):
        state = waiting(item)
        if state.get("reason") != "CrashLoopBackOff":
            continue
        results.append(Finding(
            issue="CrashLoopBackOff", severity=Severity.HIGH, container=container_name(item),
            evidence=("Waiting reason: CrashLoopBackOff",) + restart_evidence(item) + exit_evidence(item, previous=True),
            possible_causes=("Application process exits during startup or execution", "Configuration or dependency initialization failure"),
            recommendations=("Inspect previous container logs with kubectl logs --previous.", "Inspect pod events using kubectl describe pod.", "Review application configuration and startup dependencies."),
        ))
    return results
