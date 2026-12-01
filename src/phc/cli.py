from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.markup import escape
from rich.prompt import Prompt
from rich.table import Table

from phc import __version__
from phc.core.check import CheckResult, Status
from phc.core.device import Device
from phc.core.discovery import discover
from phc.core.registry import ALL_CHECKS
from phc.core.runner import run_checks
from phc.manual.checklist import ManualStep, run_checklist
from phc.report.json_report import write_json

app = typer.Typer(help="Phone Health Check: inspect Android/iOS phones over USB, no app install needed.")
console = Console()

STATUS_STYLE = {
    Status.PASS: "[green]PASS[/]",
    Status.WARN: "[yellow]WARN[/]",
    Status.FAIL: "[red]FAIL[/]",
    Status.SKIPPED: "[dim]SKIP[/]",
    Status.UNSUPPORTED: "[dim]N/A[/]",
    Status.ERROR: "[magenta]ERROR[/]",
}


def _pick_device(serial: Optional[str]) -> Device:
    devices, warnings = discover()
    for w in warnings:
        console.print(f"[dim]! {escape(w)}[/]")
    if serial:
        devices = [d for d in devices if serial in (getattr(d, "serial", None), getattr(d, "udid", None))]
    if not devices:
        console.print("[red]No phone found.[/] Check the cable, USB debugging (Android) or 'Trust' (iPhone).")
        raise typer.Exit(1)
    if len(devices) > 1:
        console.print("[yellow]Multiple devices found, use --serial to pick one. Using the first.[/]")
    return devices[0]


def _fmt_metrics(r: CheckResult) -> str:
    return ", ".join(f"{k}={v}" for k, v in r.metrics.items() if v is not None and k != "mode")


@app.command()
def devices() -> None:
    """List connected phones."""
    found, warnings = discover()
    for w in warnings:
        console.print(f"[dim]! {escape(w)}[/]")
    table = Table("Platform", "Serial/UDID", "Model", "OS")
    for d in found:
        i = d.info()
        table.add_row(i.platform.value, i.serial, i.model, i.os_version)
    console.print(table if found else "[yellow]No devices.[/]")


@app.command()
def scan(
    serial: Optional[str] = typer.Option(None, help="Serial (Android) or UDID (iOS)"),
    manual: bool = typer.Option(False, "--manual", "-m", help="Also run the manual technician checklist"),
    out: Optional[Path] = typer.Option(None, help="JSON report path (default: reports/<serial>-<time>.json)"),
) -> None:
    """Scan device health and write a report."""
    device = _pick_device(serial)
    info = device.info()
    console.rule(f"{info.model} • {info.os_version} • {info.serial}")

    with console.status("Running automatic checks..."):
        report = run_checks(device, ALL_CHECKS)

    if manual:
        def ask(step: ManualStep):
            console.print(f"\n[bold]{step.name}[/]: {step.instruction}")
            ans = Prompt.ask("  Result", choices=["p", "w", "f", "s"], default="p",
                             show_choices=True)
            note = Prompt.ask("  Note", default="") if ans in ("w", "f") else ""
            return {"p": Status.PASS, "w": Status.WARN, "f": Status.FAIL, "s": Status.SKIPPED}[ans], note

        console.print("\n[bold]Manual checklist[/] (p=pass, w=warn, f=fail, s=skip)")
        report.results += run_checklist(device.platform, ask)

    table = Table("Check", "Result", "Metrics", "Note", show_lines=False)
    for r in report.results:
        table.add_row(r.name, STATUS_STYLE[r.status], escape(_fmt_metrics(r)), escape(r.note))
    console.print(table)
    console.print(f"\n[bold]Overall score: {report.score if report.score is not None else '—'}/100[/]")

    path = out or Path("reports") / f"{info.serial}-{datetime.now():%Y%m%d-%H%M%S}.json"
    console.print(f"Report: {write_json(report, path)}")


@app.command()
def version() -> None:
    console.print(__version__)


if __name__ == "__main__":
    app()
