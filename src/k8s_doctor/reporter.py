"""Rich terminal rendering, separate from diagnostic logic."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from k8s_doctor.models import Report


def render(report: Report, console: Console) -> None:
    console.print(Panel.fit(f"[bold]Pod:[/bold] {report.pod_name}\n[bold]Namespace:[/bold] {report.namespace}", title="k8s-doctor"))
    if not report.findings:
        console.print("[green]No supported failure patterns detected.[/green]")
        console.print("[dim]This does not guarantee the pod or application is healthy.[/dim]")
        return
    for finding in report.findings:
        table = Table(title=f"{finding.issue} [{finding.severity.value}]", show_header=False, expand=True)
        table.add_column("Field", style="bold cyan", width=20)
        table.add_column("Details")
        table.add_row("Container", finding.container or "Pod-level")
        table.add_row("Observed evidence", "\n".join(f"• {x}" for x in finding.evidence))
        table.add_row("Possible causes", "\n".join(f"• {x}" for x in finding.possible_causes))
        table.add_row("Next steps", "\n".join(f"{i}. {x}" for i, x in enumerate(finding.recommendations, 1)))
        console.print(table)
    console.print("[dim]Possible causes are hypotheses, not confirmed root causes.[/dim]")
