from typing import Any

from k8s_doctor.models import Finding, Severity
from k8s_doctor.rules.common import container_name, statuses, waiting


REASONS = {"CreateContainerConfigError", "CreateContainerError", "RunContainerError"}


def check(pod: dict[str, Any]) -> list[Finding]:
    results = []
    for _, item in statuses(pod):
        state = waiting(item)
        reason = state.get("reason")
        if reason not in REASONS:
            continue
        evidence = [f"Waiting reason: {reason}"]
        if isinstance(state.get("message"), str) and state["message"]:
            evidence.append(f"Kubernetes message: {state['message']}")
        results.append(Finding(
            issue="ContainerStartupFailure", severity=Severity.HIGH, container=container_name(item),
            evidence=tuple(evidence),
            possible_causes=("Container configuration is invalid or incomplete", "Runtime could not create or start the container"),
            recommendations=("Inspect pod events and waiting-state message.", "Check referenced ConfigMaps, Secrets, and container configuration."),
        ))
    return results
