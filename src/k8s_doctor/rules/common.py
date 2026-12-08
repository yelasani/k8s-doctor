"""Defensive accessors for partially populated Pod snapshots."""

from collections.abc import Iterator
from typing import Any


def obj(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def statuses(pod: dict[str, Any]) -> Iterator[tuple[str, dict[str, Any]]]:
    status = obj(pod.get("status"))
    for key in ("initContainerStatuses", "containerStatuses"):
        entries = status.get(key, [])
        if isinstance(entries, list):
            for item in entries:
                if isinstance(item, dict):
                    yield ("init" if key.startswith("init") else "app"), item


def container_name(item: dict[str, Any]) -> str:
    value = item.get("name")
    return value if isinstance(value, str) and value else "<unknown>"


def waiting(item: dict[str, Any]) -> dict[str, Any]:
    return obj(obj(item.get("state")).get("waiting"))


def terminated(item: dict[str, Any], previous: bool = False) -> dict[str, Any]:
    state_key = "lastState" if previous else "state"
    return obj(obj(item.get(state_key)).get("terminated"))


def restart_evidence(item: dict[str, Any]) -> tuple[str, ...]:
    count = item.get("restartCount")
    return (f"Restart count: {count}",) if isinstance(count, int) and not isinstance(count, bool) else ()


def exit_evidence(item: dict[str, Any], previous: bool = False) -> tuple[str, ...]:
    state = terminated(item, previous=previous)
    prefix = "Previous" if previous else "Current"
    code = state.get("exitCode")
    return (f"{prefix} exit code: {code}",) if isinstance(code, int) and not isinstance(code, bool) else ()
