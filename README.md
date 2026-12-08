# k8s-doctor 🩺

**Offline, evidence-based Kubernetes Pod diagnostics from a single JSON file.**

Kubernetes troubleshooting often starts with reading nested `kubectl get pod -o json` output. `k8s-doctor` identifies common, observable failure signals and produces a structured report with supporting evidence, *possible* causes, and recommended investigation steps. It does not guess root causes or change your cluster.

## Features

- Detects `CrashLoopBackOff`, `OOMKilled`, `ImagePullBackOff`, `ErrImagePull`, `Pending`, and explicit container creation/startup errors.
- Supports multiple containers, including init-container statuses.
- Displays container name, restart count, exit code, and waiting/termination reasons **when present and relevant**.
- Separates **observations** from **hypotheses**.
- Human-readable Rich terminal report or machine-readable JSON output.
- Offline-first: no AWS credentials, kubeconfig, or running Kubernetes cluster needed.
- Deterministic Pytest suite and GitHub Actions CI.

## Quick start (Windows PowerShell)

Requires Python 3.11+ and Git.

```powershell
git clone https://github.com/YOUR_USERNAME/k8s-doctor.git
cd k8s-doctor
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
k8s-doctor diagnose samples/crashloop.json
```

If `py -3.11` is unavailable, use `python -m venv .venv` with Python 3.11+.

## Usage

```powershell
k8s-doctor --help
k8s-doctor version
k8s-doctor diagnose samples/oomkilled.json
k8s-doctor diagnose samples/pending.json
k8s-doctor diagnose samples/crashloop.json --output json
python -m pytest -v
```

Optional: capture a Pod snapshot from a cluster using `kubectl` (only if you already have access):

```powershell
kubectl get pod payment-api -n production -o json > pod.json
k8s-doctor diagnose pod.json
```

**Sample output (abridged)**

```text
k8s-doctor
Pod: payment-api
Namespace: production

CrashLoopBackOff [HIGH]
Container: payment-api
Observed evidence:
  Waiting reason: CrashLoopBackOff
  Restart count: 12
  Previous exit code: 1
Possible causes:
  Application process exits during startup or execution
  Configuration or dependency initialization failure
Next steps:
  Inspect previous container logs with kubectl logs --previous.
  Inspect pod events using kubectl describe pod.

Possible causes are hypotheses, not confirmed root causes.
```

## Architecture

```text
Pod JSON file
     |
     v
loader.py (parse + minimal validation)
     |
     v
engine.py (runs pure rules)
     +--> rules/crashloop.py
     +--> rules/oom.py
     +--> rules/image_pull.py
     +--> rules/pending.py
     +--> rules/startup.py
     |
     v
models.py (Report / Finding)
     |
     +--> reporter.py (Rich terminal)
     +--> cli.py (JSON serialization / CLI entry point)
```

- `cli.py`: CLI argument parsing and error handling.
- `loader.py`: input validation, independent of CLI.
- `engine.py`: rule orchestration, independent of presentation.
- `rules/`: focused, testable checks.
- `models.py`: immutable report containers (tuple-based collections).
- `reporter.py`: human-readable formatting.
- `tests/`: fixture-based regression and CLI tests.

## Design decisions

1. **Offline first:** snapshots make diagnosis reproducible and CI-friendly.
2. **Evidence before hypotheses:** Kubernetes status fields support findings, not certain root-cause claims.
3. **Multiple findings:** one Pod can have multiple simultaneous conditions, such as Pending and ImagePullBackOff.
4. **Conservative severity:** HIGH and WARNING are default diagnostic priorities, not inferred customer impact.
5. **No automatic remediation:** recommended actions are read-only investigations.
6. **Minimal dependencies:** Typer, Rich, and Pytest; no database, cloud SDK, or cluster client.

## Limitations

- Snapshot-based: no event history, logs, metrics, or live Kubernetes API calls.
- `Pending` may be normal; it is not automatically a failure.
- An exit code of `137` **alone** does not prove an OOM kill. Detection requires the `OOMKilled` termination reason.
- Rule coverage is intentionally narrow; an empty findings list **does not mean healthy**.
- Minimal schema validation; malformed deeply nested fields may be ignored rather than fully rejected.
- Severity is a heuristic, not an incident priority or SLO impact estimate.
- Recommended `kubectl` investigations require appropriate cluster access; running the tool does not.

## Development

```powershell
python -m pip install -e ".[dev]"
python -m pytest -v
```

GitHub Actions tests Python 3.11, 3.12, and 3.13 on pushes and pull requests.

## Future improvements

- Optional live Kubernetes client and namespace selection.
- Pod events, logs, and resource requests/limits correlation.
- Additional failure signals (probe failures, unschedulable constraints, volume mount issues).
- JSON Schema validation and typed Kubernetes status parsing.
- Configurable rules and severity thresholds.

## Security and privacy

Pod snapshots can contain sensitive environment values, annotations, and infrastructure metadata. **Review and sanitize real Pod JSON before sharing or committing it.** The bundled samples are synthetic.

## License

MIT. See [LICENSE](LICENSE).
