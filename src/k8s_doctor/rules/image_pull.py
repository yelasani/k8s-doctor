from typing import Any

from k8s_doctor.models import Finding, Severity
from k8s_doctor.rules.common import container_name, statuses, waiting


REASONS = {"ImagePullBackOff", "ErrImagePull"}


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
            issue=reason, severity=Severity.HIGH, container=container_name(item),
            evidence=tuple(evidence),
            possible_causes=("Image reference or tag is incorrect", "Registry access, authentication, or network failure"),
            recommendations=("Verify the image name and tag.", "Inspect pod events for registry errors.", "Check image pull secrets and registry connectivity."),
        ))
    return results
