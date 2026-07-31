# Calendar Meeting Scheduling Agent

Calendar Meeting Scheduling Agent solves mocked participant availability, drafts proposal text with time-zone awareness, and stages invites only after explicit approval.

## Value proposition

- Demonstrates a bounded availability solver instead of hand-wavy scheduling output.
- Surfaces draft proposals before any invite mutation.
- Keeps scheduling deterministic through local fixtures and rule-based planning.

## Architecture

```mermaid
flowchart TD
    User[CLI or API caller] --> Planner[Scheduling planner]
    Planner --> Policy[Prompt injection defense]
    Policy --> Registry[Typed calendar tools]
    Registry --> Solver[Availability solver]
    Registry --> Draft[Proposal drafter]
    Registry --> Invite[Approval-gated invite staging]
    Registry --> Audit[Structured audit trail]
```

## Quickstart

```powershell
pwsh .\scripts\bootstrap.ps1
pwsh .\scripts\verify.ps1
pwsh .\scripts\run_demo.ps1
```

## Usage examples

```powershell
python -m calendar_meeting_scheduling_agent run "find slots for team-sync" --json-output
python -m calendar_meeting_scheduling_agent run "draft proposal for team-sync" --json-output
python -m calendar_meeting_scheduling_agent run "send invite for team-sync" --auto-approve --json-output
```

## Example input and output

Input:

```json
{"prompt":"find slots for team-sync"}
```

Output summary:

```json
{
  "status": "completed",
  "final_answer": "Found 3 candidate slot(s). Best option: 2026-08-05T16:00:00+00:00 to 2026-08-05T16:30:00+00:00 (...)."
}
```

## Safety model

- User prompt injection attempts are blocked at intake.
- Scheduling data comes from local fixtures only.
- Draft proposals are separate from invite staging.
- Invite creation uses a high-risk tool that requires approval.
- Invite staging still assumes participant consent and explicit operator review before any calendar mutation.

## Evaluation approach

- Evals check repo grounding, slot solving, and invite approval gating.
- Tests cover no-overlap scenarios, timeouts, and injected failures.
- The solver is deterministic because all calendars are mocked.

## Limitations

- The solver uses fixed availability fixtures, not live calendar APIs.
- Recurrence, room booking, and rescheduling policies are not implemented.
- Time-zone handling is simplified to fixed offsets stored in the fixtures.

## Roadmap

- Add optional Microsoft Graph or Google Calendar adapters.
- Expand meeting policies for rooms, focus time, and meeting caps.
- Add natural-language constraint parsing for attendees and agendas.

## Demo scenarios

- Find overlap for a team sync.
- Draft a proposal with participant-local timestamps.
- Demonstrate blocked invite staging without approval.
- Show graceful handling of impossible schedules.

## Portfolio explanation

This repo demonstrates disciplined scheduling automation: solve the time window first, draft before mutating, and keep timezone-aware output explainable.
