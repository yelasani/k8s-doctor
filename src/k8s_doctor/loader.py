"""Read and minimally validate Kubernetes Pod JSON snapshots."""

import json
from pathlib import Path
from typing import Any


class PodLoadError(ValueError):
    """Input cannot be interpreted as a Kubernetes Pod snapshot."""


def load_pod(path: str | Path) -> dict[str, Any]:
    file_path = Path(path)
    try:
        with file_path.open(encoding="utf-8-sig") as handle:
            pod = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PodLoadError(f"Cannot load {file_path}: {exc}") from exc
    validate_pod(pod)
    return pod


def validate_pod(pod: Any) -> None:
    if not isinstance(pod, dict) or pod.get("kind") != "Pod":
        raise PodLoadError("Expected a Kubernetes JSON object with kind 'Pod'.")
    metadata = pod.get("metadata")
    if not isinstance(metadata, dict) or not isinstance(metadata.get("name"), str) or not metadata["name"].strip():
        raise PodLoadError("Pod metadata.name must be a nonempty string.")
    if "namespace" in metadata and not isinstance(metadata["namespace"], str):
        raise PodLoadError("Pod metadata.namespace must be a string.")
    status = pod.get("status")
    if not isinstance(status, dict):
        raise PodLoadError("Pod status must be an object.")
    for key in ("containerStatuses", "initContainerStatuses"):
        entries = status.get(key, [])
        if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
            raise PodLoadError(f"Pod status.{key} must be a list of objects.")
