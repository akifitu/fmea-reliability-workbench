"""Export FMEA analysis results."""

from __future__ import annotations

from csv import DictWriter
from html import escape
from pathlib import Path
from typing import Iterable, Mapping

from .analysis import AnalysisResult


def export_reports(result: AnalysisResult, export_dir: Path | str) -> None:
    """Write Markdown, CSV, and HTML outputs for the FMEA workbench."""
    export_path = Path(export_dir)
    export_path.mkdir(parents=True, exist_ok=True)
    _write_text(export_path / "fmea-summary.md", _render_summary_markdown(result))
    _write_csv(export_path / "failure-mode-register.csv", result.failure_rows)
    _write_csv(export_path / "mitigation-traceability.csv", result.mitigation_rows)
    _write_csv(export_path / "critical-risks.csv", result.critical_rows)
    _write_text(export_path / "fmea-dashboard.html", _render_dashboard_html(result))


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _write_csv(path: Path, rows: Iterable[Mapping[str, str]]) -> None:
    row_list = list(rows)
    if not row_list:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(handle, fieldnames=list(row_list[0].keys()))
        writer.writeheader()
        writer.writerows(row_list)


def _render_summary_markdown(result: AnalysisResult) -> str:
    summary = result.summary
    errors = "\n".join(f"- {message}" for message in result.errors) or "- None"
    warnings = "\n".join(f"- {message}" for message in result.warnings) or "- None"
    critical_lines = "\n".join(
        f"- {row['id']}: {row['failure_mode']} (initial RPN {row['initial_rpn']}, residual {row['residual_rpn']})"
        for row in result.critical_rows
    ) or "- None"
    return (
        "# FMEA Summary\n\n"
        f"- Functions: {summary['function_count']}\n"
        f"- Requirements: {summary['requirement_count']}\n"
        f"- Failure modes: {summary['failure_mode_count']}\n"
        f"- Critical risks: {summary['critical_risk_count']}\n"
        f"- Highest initial risk: {summary['largest_risk_id']} (RPN {summary['largest_risk_rpn']})\n"
        f"- Mitigated items: {summary['mitigated_count']}\n"
        f"- Open or in-work items: {summary['open_count']}\n"
        f"- Errors: {summary['error_count']}\n"
        f"- Warnings: {summary['warning_count']}\n\n"
        "## Critical Risks\n\n"
        f"{critical_lines}\n\n"
        "## Errors\n\n"
        f"{errors}\n\n"
        "## Warnings\n\n"
        f"{warnings}\n"
    )


def _render_dashboard_html(result: AnalysisResult) -> str:
    summary = result.summary
    cards = [
        ("Failure modes", str(summary["failure_mode_count"])),
        ("Critical risks", str(summary["critical_risk_count"])),
        ("Highest RPN item", summary["largest_risk_id"]),
        ("Open or in-work", str(summary["open_count"])),
    ]
    card_html = "\n".join(
        f"<article class=\"card\"><span>{escape(label)}</span><strong>{escape(value)}</strong></article>"
        for label, value in cards
    )
    critical_table = _render_table(
        result.critical_rows,
        ["id", "subsystem", "failure_mode", "initial_rpn", "residual_rpn", "review_status"],
        "No critical risks available.",
    )
    mitigation_table = _render_table(
        result.mitigation_rows,
        ["failure_mode_id", "action", "owner", "review_status", "affected_requirements"],
        "No mitigation rows available.",
    )
    register_table = _render_table(
        result.failure_rows,
        ["id", "function_name", "subsystem", "review_status", "initial_rpn", "residual_rpn", "risk_reduction"],
        "No failure rows available.",
    )
    error_items = "".join(f"<li>{escape(message)}</li>" for message in (result.errors or ["None"]))
    warning_items = "".join(f"<li>{escape(message)}</li>" for message in (result.warnings or ["None"]))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>FMEA and Reliability Workbench</title>
  <style>
    :root {{
      --bg: #f4eee8;
      --panel: rgba(255, 251, 247, 0.9);
      --ink: #231f1b;
      --muted: #6b635b;
      --accent: #7c2d12;
      --accent-dark: #521e0c;
      --line: rgba(35, 31, 27, 0.12);
      --shadow: 0 18px 40px rgba(52, 29, 18, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Avenir Next", "Segoe UI", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(124, 45, 18, 0.16), transparent 28%),
        radial-gradient(circle at top right, rgba(20, 83, 45, 0.10), transparent 24%),
        linear-gradient(180deg, #fffaf5 0%, var(--bg) 100%);
    }}
    main {{
      width: min(1180px, calc(100% - 32px));
      margin: 0 auto;
      padding: 32px 0 56px;
    }}
    .hero {{
      border-radius: 28px;
      padding: 30px;
      color: #fffaf5;
      background: linear-gradient(135deg, rgba(124, 45, 18, 0.95), rgba(82, 30, 12, 0.95));
      box-shadow: var(--shadow);
    }}
    h1, h2 {{
      margin: 0 0 12px;
      font-family: "Baskerville", "Georgia", serif;
      letter-spacing: 0.02em;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin: 22px 0;
    }}
    .card, section {{
      background: var(--panel);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
    }}
    .card {{
      border-radius: 22px;
      padding: 20px;
      min-height: 120px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .card span {{
      color: var(--muted);
      text-transform: uppercase;
      font-size: 0.84rem;
      letter-spacing: 0.07em;
    }}
    .card strong {{
      color: var(--accent-dark);
      font-size: 1.9rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }}
    section {{
      border-radius: 24px;
      padding: 22px;
      overflow: hidden;
    }}
    .wide {{
      grid-column: 1 / -1;
    }}
    .section-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 12px;
      margin-bottom: 14px;
    }}
    .section-head span {{
      color: var(--muted);
      font-size: 0.92rem;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.94rem;
    }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      text-transform: uppercase;
      font-size: 0.8rem;
      letter-spacing: 0.06em;
    }}
    tr:last-child td {{
      border-bottom: 0;
    }}
    ul {{
      margin: 0;
      padding-left: 20px;
    }}
    .footnote {{
      margin-top: 18px;
      color: var(--muted);
      font-size: 0.92rem;
    }}
    @media (max-width: 860px) {{
      .grid {{
        grid-template-columns: 1fr;
      }}
      main {{
        width: min(100% - 18px, 1180px);
      }}
    }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <h1>FMEA and Reliability Workbench</h1>
      <p>Autonomous emergency supply drone reliability review pack. The dashboard highlights the highest-risk failure modes, residual risk after mitigation, and requirement traceability.</p>
    </section>
    <div class="metrics">{card_html}</div>
    <div class="grid">
      <section>
        <div class="section-head"><h2>Critical Risks</h2><span>Initial RPN at or above 150</span></div>
        {critical_table}
      </section>
      <section>
        <div class="section-head"><h2>Mitigation Traceability</h2><span>Action-to-requirement linkage</span></div>
        {mitigation_table}
      </section>
      <section class="wide">
        <div class="section-head"><h2>Failure Register</h2><span>All analyzed failure modes</span></div>
        {register_table}
      </section>
      <section>
        <div class="section-head"><h2>Validation Errors</h2><span>Must be fixed before review closure</span></div>
        <ul>{error_items}</ul>
      </section>
      <section>
        <div class="section-head"><h2>Validation Warnings</h2><span>Review observations</span></div>
        <ul>{warning_items}</ul>
      </section>
    </div>
    <p class="footnote">Generated from machine-readable FMEA data using the local CLI. Intended for portfolio and engineering review use.</p>
  </main>
</body>
</html>
"""


def _render_table(rows: Iterable[Mapping[str, str]], columns: list[str], empty_message: str) -> str:
    row_list = list(rows)
    if not row_list:
        return f"<p>{escape(empty_message)}</p>"
    header_html = "".join(f"<th>{escape(column.replace('_', ' '))}</th>" for column in columns)
    body_html = []
    for row in row_list:
        body_html.append(
            "<tr>" + "".join(f"<td>{escape(str(row.get(column, '')))}</td>" for column in columns) + "</tr>"
        )
    return f"<table><thead><tr>{header_html}</tr></thead><tbody>{''.join(body_html)}</tbody></table>"

