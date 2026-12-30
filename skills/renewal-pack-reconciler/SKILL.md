# Renewal Pack Reconciler

Reconciles broker renewal exports against policy schedules, highlights rate deltas above 10%, and stages a client follow-up draft for human review.

## Constraints
- Never mutate CRM records or dispatch external email directly from the container.
- Emit a diff manifest and output summary for Action Gateway inspection.
