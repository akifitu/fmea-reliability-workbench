"""Validation and risk analysis logic for the FMEA workbench."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Sequence


VALID_REVIEW_STATUSES = {"open", "in_work", "mitigated", "accepted", "closed"}
HIGH_RPN_THRESHOLD = 150


@dataclass
class AnalysisResult:
    errors: List[str]
    warnings: List[str]
    summary: Dict[str, Any]
    failure_rows: List[Dict[str, str]]
    mitigation_rows: List[Dict[str, str]]
    critical_rows: List[Dict[str, str]]


def analyze_dataset(dataset: Mapping[str, List[Dict[str, Any]]]) -> AnalysisResult:
    """Validate the FMEA dataset and calculate risk metrics."""
    errors: List[str] = []
    warnings: List[str] = []

    functions = dataset["functions"]
    requirements = dataset["requirements"]
    failure_modes = dataset["failure_modes"]

    _check_duplicate_ids(functions, "functions", errors)
    _check_duplicate_ids(requirements, "requirements", errors)
    _check_duplicate_ids(failure_modes, "failure_modes", errors)

    functions_by_id = {item["id"]: item for item in functions}
    requirements_by_id = {item["id"]: item for item in requirements}

    failure_rows: List[Dict[str, str]] = []
    mitigation_rows: List[Dict[str, str]] = []

    for failure_mode in failure_modes:
        _validate_failure_mode(failure_mode, functions_by_id, requirements_by_id, errors, warnings)
        failure_rows.append(_build_failure_row(failure_mode, functions_by_id))
        mitigation_rows.extend(_build_mitigation_rows(failure_mode, requirements_by_id))

    failure_rows.sort(key=lambda row: (int(row["initial_rpn"]), row["id"]), reverse=True)
    critical_rows = [row for row in failure_rows if int(row["initial_rpn"]) >= HIGH_RPN_THRESHOLD]
    summary = _build_summary(functions, requirements, failure_rows, critical_rows, errors, warnings)

    return AnalysisResult(
        errors=errors,
        warnings=warnings,
        summary=summary,
        failure_rows=failure_rows,
        mitigation_rows=mitigation_rows,
        critical_rows=critical_rows,
    )


def _check_duplicate_ids(records: Sequence[Mapping[str, Any]], label: str, errors: List[str]) -> None:
    seen = set()
    for record in records:
        record_id = record.get("id")
        if record_id in seen:
            errors.append(f"{label}: duplicate id '{record_id}' detected.")
        seen.add(record_id)


def _validate_failure_mode(
    failure_mode: Mapping[str, Any],
    functions_by_id: Mapping[str, Mapping[str, Any]],
    requirements_by_id: Mapping[str, Mapping[str, Any]],
    errors: List[str],
    warnings: List[str],
) -> None:
    if failure_mode.get("function_id") not in functions_by_id:
        errors.append(f"{failure_mode['id']}: unknown function '{failure_mode.get('function_id')}'.")

    for field in (
        "severity",
        "occurrence",
        "detection",
        "residual_severity",
        "residual_occurrence",
        "residual_detection",
    ):
        _validate_scale(failure_mode["id"], field, failure_mode.get(field), errors)

    if failure_mode.get("review_status") not in VALID_REVIEW_STATUSES:
        errors.append(
            f"{failure_mode['id']}: invalid review_status '{failure_mode.get('review_status')}'."
        )

    related_requirements = failure_mode.get("related_requirements", [])
    if not related_requirements:
        errors.append(f"{failure_mode['id']}: at least one related requirement is required.")
    for requirement_id in related_requirements:
        if requirement_id not in requirements_by_id:
            errors.append(f"{failure_mode['id']}: unknown requirement '{requirement_id}'.")

    initial_rpn = _compute_rpn(
        failure_mode["severity"], failure_mode["occurrence"], failure_mode["detection"]
    )
    residual_rpn = _compute_rpn(
        failure_mode["residual_severity"],
        failure_mode["residual_occurrence"],
        failure_mode["residual_detection"],
    )

    if residual_rpn > initial_rpn:
        errors.append(f"{failure_mode['id']}: residual RPN must not exceed initial RPN.")
    if initial_rpn >= HIGH_RPN_THRESHOLD and not failure_mode.get("recommended_actions"):
        errors.append(f"{failure_mode['id']}: high-RPN item requires recommended_actions.")
    if residual_rpn == initial_rpn:
        warnings.append(f"{failure_mode['id']}: mitigation did not reduce RPN.")


def _validate_scale(item_id: str, field: str, value: Any, errors: List[str]) -> None:
    if not isinstance(value, int) or value < 1 or value > 10:
        errors.append(f"{item_id}: {field} must be an integer between 1 and 10.")


def _build_failure_row(
    failure_mode: Mapping[str, Any], functions_by_id: Mapping[str, Mapping[str, Any]]
) -> Dict[str, str]:
    function = functions_by_id.get(
        failure_mode["function_id"],
        {"name": "UNKNOWN", "subsystem": "unknown"},
    )
    initial_rpn = _compute_rpn(
        failure_mode["severity"], failure_mode["occurrence"], failure_mode["detection"]
    )
    residual_rpn = _compute_rpn(
        failure_mode["residual_severity"],
        failure_mode["residual_occurrence"],
        failure_mode["residual_detection"],
    )
    return {
        "id": failure_mode["id"],
        "function_id": failure_mode["function_id"],
        "function_name": function["name"],
        "subsystem": function["subsystem"],
        "failure_mode": failure_mode["failure_mode"],
        "owner": failure_mode["owner"],
        "review_status": failure_mode["review_status"],
        "severity": str(failure_mode["severity"]),
        "occurrence": str(failure_mode["occurrence"]),
        "detection": str(failure_mode["detection"]),
        "initial_rpn": str(initial_rpn),
        "residual_rpn": str(residual_rpn),
        "risk_reduction": str(initial_rpn - residual_rpn),
        "related_requirements": "; ".join(failure_mode["related_requirements"]),
    }


def _build_mitigation_rows(
    failure_mode: Mapping[str, Any], requirements_by_id: Mapping[str, Mapping[str, Any]]
) -> List[Dict[str, str]]:
    actions = failure_mode.get("recommended_actions", [])
    requirement_titles = [
        requirements_by_id.get(requirement_id, {"title": "UNKNOWN"})["title"]
        for requirement_id in failure_mode["related_requirements"]
    ]
    return [
        {
            "failure_mode_id": failure_mode["id"],
            "action": action,
            "owner": failure_mode["owner"],
            "review_status": failure_mode["review_status"],
            "affected_requirements": "; ".join(failure_mode["related_requirements"]),
            "requirement_titles": "; ".join(requirement_titles),
        }
        for action in actions
    ]


def _build_summary(
    functions: Sequence[Mapping[str, Any]],
    requirements: Sequence[Mapping[str, Any]],
    failure_rows: Sequence[Mapping[str, str]],
    critical_rows: Sequence[Mapping[str, str]],
    errors: Sequence[str],
    warnings: Sequence[str],
) -> Dict[str, Any]:
    status_counts = Counter(row["review_status"] for row in failure_rows)
    largest = failure_rows[0] if failure_rows else None
    return {
        "function_count": len(functions),
        "requirement_count": len(requirements),
        "failure_mode_count": len(failure_rows),
        "critical_risk_count": len(critical_rows),
        "largest_risk_id": largest["id"] if largest else "none",
        "largest_risk_rpn": largest["initial_rpn"] if largest else "0",
        "mitigated_count": status_counts["mitigated"],
        "open_count": status_counts["open"] + status_counts["in_work"],
        "error_count": len(errors),
        "warning_count": len(warnings),
    }


def _compute_rpn(severity: int, occurrence: int, detection: int) -> int:
    return int(severity) * int(occurrence) * int(detection)

