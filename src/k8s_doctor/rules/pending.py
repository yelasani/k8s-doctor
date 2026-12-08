from typing import Any

from k8s_doctor.models import Finding, Severity
from k8s_doctor.rules.common import obj


def check(pod: dict[str, Any]) -> list[Finding]:
    status = obj(pod.get("status"))
    if status.get("phase") != "Pending":
        return []
    evidence = ["Pod phase: Pending"]
    conditions = status.get("conditions", [])
    if isinstance(conditions, list):
        for condition in conditions:
            if not isinstance(condition, dict):
                continue
            if condition.get("type") == "PodScheduled" and condition.get("status") == "False":
                evidence.append("PodScheduled condition: False")
                if isinstance(condition.get("reason"), str):
                    evidence.append(f"Scheduling reason: {condition['reason']}")
                if isinstance(condition.get("message"), str):
                    evidence.append(f"Scheduling message: {condition['message']}")
    return [Finding(
        issue="Pending", severity=Severity.WARNING, container=None,
        evidence=tuple(evidence),
        possible_causes=("Pod may be awaiting scheduling, volume setup, or image download", "Pending can also be a normal transitional state"),
        recommendations=("Inspect pod events using kubectl describe pod.", "Check scheduling constraints, node capacity, and persistent volume claims."),
    )]
