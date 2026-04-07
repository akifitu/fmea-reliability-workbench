# FMEA Method

## Scales

- `severity`: 1 to 10
- `occurrence`: 1 to 10
- `detection`: 1 to 10

## Calculations

- `initial_rpn = severity * occurrence * detection`
- `residual_rpn = residual_severity * residual_occurrence * residual_detection`

## Review Logic

1. Every failure mode must map to a valid system function.
2. Every failure mode must link to at least one affected requirement.
3. High-risk items require mitigation actions.
4. Residual risk should not exceed initial risk.
5. Items with review status `closed` should include implemented mitigations and residual scores.

## Typical Review Outputs

- full failure-mode register
- critical-risk shortlist
- mitigation-to-requirement traceability
- HTML review dashboard for the board package

