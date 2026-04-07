# FMEA and Reliability Workbench

`FMEA and Reliability Workbench` is a portfolio-focused systems engineering repository for structuring failure modes, calculating risk priority values, and tracing mitigations back to affected functions and requirements.

The case study models an **Autonomous Emergency Supply Drone System**. The repo shows how a systems engineer can move from failure narratives to structured reliability analysis with reproducible severity, occurrence, detection, and residual-risk calculations.

## What This Repo Demonstrates

- structured FMEA data modeling
- initial and residual RPN calculation
- mitigation and control traceability
- requirement linkage for reliability actions
- static HTML and CSV review artifacts
- testable, CI-friendly automation

## Repository Map

```text
.
|-- data/                     # Functions, requirements, and failure modes in JSON
|-- docs/                     # Mission context and FMEA review method
|-- reports/                  # Generated FMEA artifacts
|-- src/fmea_workbench/       # Loaders, analyzer, exporters, CLI
|-- tests/                    # Regression coverage
|-- .github/workflows/        # CI pipeline
|-- Makefile                  # Common commands
`-- README.md
```

## Quick Start

```bash
make test
make analyze
```

Or run the CLI directly:

```bash
PYTHONPATH=src python3 -m fmea_workbench.cli analyze --data-dir data --export-dir reports
```

## Generated Outputs

The analysis export writes:

- `reports/fmea-summary.md`
- `reports/failure-mode-register.csv`
- `reports/mitigation-traceability.csv`
- `reports/critical-risks.csv`
- `reports/fmea-dashboard.html`

## Data Model

The source of truth is split into:

- `data/functions.json`
- `data/requirements.json`
- `data/failure_modes.json`

The validator checks:

- duplicate IDs
- valid function and requirement references
- 1-10 integer scales for severity, occurrence, and detection
- residual risk not exceeding initial risk
- mitigation actions on high-RPN items
- closed mitigations still linking back to affected requirements

## Documentation Index

- [docs/README.md](docs/README.md)
- [docs/system_context.md](docs/system_context.md)
- [docs/fmea_method.md](docs/fmea_method.md)

## Why This Works In A Portfolio

Reviewers can inspect the source reliability data, the calculation logic, and the generated review outputs in one place. It shows reliability engineering discipline instead of a static spreadsheet dump.

