# Safety

## Key controls
- Prompt injection defense before planning.
- Mock-only availability fixtures.
- Explicit separation between proposal drafting and invite staging.
- Approval required for invite mutation.

## Failure modes covered by tests
- No-overlap scenarios.
- Approval denial.
- Timeout and forced tool failure.

## Residual risk
A production-grade provider adapter would need attendee privacy rules, double-booking policies, and real timezone/DST libraries.
