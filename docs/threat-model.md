# Threat Model

## Assets
- Availability fixtures
- Proposed times
- Invite approval history
- Operator trust

## Trust boundaries
- User prompts
- Mocked participant calendars
- Optional future calendar provider adapters

## Main threats and mitigations
- Prompt injection -> blocked before plan execution.
- Undesired invite creation -> separated high-risk tool with approval.
- Time-zone confusion -> explicit offsets and summary text in the response.
- Silent solver failure -> surfaced through audit events and tests.
