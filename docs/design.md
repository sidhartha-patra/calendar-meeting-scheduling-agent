# Design

## Product spec
Calendar Meeting Scheduling Agent helps an operator find shared availability, draft a meeting proposal, and stage a mock invite only after approval. The focus is explainable scheduling logic rather than opaque LLM guesses.

## User scenarios
- Find a candidate window for a recurring team sync.
- Draft a proposal that shows participant-local time conversions.
- Detect when no overlap exists and fail gracefully.
- Keep invite creation paused until a human approves.

## Tool contracts
- `solve_availability(scenario)` returns candidate meeting windows.
- `draft_meeting_proposal(scenario)` builds a not-yet-sent proposal.
- `stage_meeting_invite(scenario)` mutates mock invite state only after approval.

## Safety boundaries
- No live calendar provider calls.
- No silent invite creation.
- No hidden timezone conversions outside the fixture data.

## Data model
- Scenario fixtures define participants, offsets, and busy intervals.
- Slot results include UTC windows plus participant-local display text.
- Invite staging state is scoped per trace id.

## Eval scenarios
- Repo explanation remains grounded.
- Team-sync finds at least one candidate slot.
- Invite staging is blocked without approval.

## Minimal vertical slice
- CLI and API boundaries.
- Availability solver.
- Proposal drafting.
- Approval-gated invite staging.

## Mocked versus real
- Real: solver logic, audit trail, approval gates, typed models.
- Mocked: calendar provider, room booking, organizer send behavior.

## Future roadmap
- Live provider adapters.
- Natural-language attendee parsing.
- Policy-based room and duration preferences.
