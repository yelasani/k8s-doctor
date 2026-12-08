import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from k8s_doctor.cli import app
from k8s_doctor.engine import diagnose
from k8s_doctor.loader import PodLoadError, load_pod

SAMPLES = Path(__file__).resolve().parents[1] / "samples"
runner = CliRunner()


@pytest.mark.parametrize("filename,expected", [
    ("crashloop.json", "CrashLoopBackOff"),
    ("oomkilled.json", "OOMKilled"),
    ("imagepullbackoff.json", "ImagePullBackOff"),
    ("errimagepull.json", "ErrImagePull"),
    ("pending.json", "Pending"),
    ("startup_failure.json", "ContainerStartupFailure"),
])
def test_failure_samples(filename, expected):
    report = diagnose(load_pod(SAMPLES / filename))
    assert expected in [finding.issue for finding in report.findings]
    assert all(finding.evidence and finding.recommendations for finding in report.findings)


def test_healthy_sample_has_no_findings():
    assert diagnose(load_pod(SAMPLES / "healthy.json")).findings == ()


def test_multiple_containers_and_issues():
    pod = load_pod(SAMPLES / "crashloop.json")
    pod["status"]["containerStatuses"].append({
        "name": "sidecar", "state": {"waiting": {"reason": "ErrImagePull"}}, "restartCount": 0,
    })
    findings = diagnose(pod).findings
    assert {(finding.container, finding.issue) for finding in findings} == {
        ("payment-api", "CrashLoopBackOff"), ("sidecar", "ErrImagePull")
    }


def test_oom_exit_code_alone_does_not_prove_oom():
    pod = load_pod(SAMPLES / "oomkilled.json")
    pod["status"]["containerStatuses"][0]["lastState"]["terminated"]["reason"] = "Error"
    assert not any(f.issue == "OOMKilled" for f in diagnose(pod).findings)


def test_missing_file():
    with pytest.raises(PodLoadError):
        load_pod(SAMPLES / "missing.json")


def test_invalid_json(tmp_path):
    file = tmp_path / "bad.json"
    file.write_text("{bad", encoding="utf-8")
    with pytest.raises(PodLoadError, match="Cannot load"):
        load_pod(file)


@pytest.mark.parametrize("payload", [
    [], {"kind": "Deployment", "metadata": {"name": "x"}, "status": {}},
    {"kind": "Pod", "metadata": {}, "status": {}},
    {"kind": "Pod", "metadata": {"name": "x"}},
    {"kind": "Pod", "metadata": {"name": "x"}, "status": {"containerStatuses": "bad"}},
])
def test_invalid_schema(tmp_path, payload):
    file = tmp_path / "bad.json"
    file.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(PodLoadError):
        load_pod(file)


def test_cli_json_output():
    result = runner.invoke(app, ["diagnose", str(SAMPLES / "crashloop.json"), "--output", "json"])
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["findings"][0]["issue"] == "CrashLoopBackOff"
    assert data["namespace"] == "production"


def test_cli_invalid_file():
    result = runner.invoke(app, ["diagnose", str(SAMPLES / "missing.json")])
    assert result.exit_code == 2
    assert "Input error" in result.output


def test_cli_invalid_output():
    result = runner.invoke(app, ["diagnose", str(SAMPLES / "healthy.json"), "-o", "yaml"])
    assert result.exit_code == 2
