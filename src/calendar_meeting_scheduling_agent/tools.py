from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .demo_data import SCENARIOS
from .models import RiskLevel, ToolCapability


class ToolExecutionError(RuntimeError):
    pass


@dataclass(slots=True)
class ToolContext:
    workspace_root: Path
    trace_id: str


@dataclass(slots=True)
class ScheduleSession:
    invites: list[str] = field(default_factory=list)


class MockCalendarService:
    def __init__(self) -> None:
        self._sessions: dict[str, ScheduleSession] = {}

    def _session(self, trace_id: str) -> ScheduleSession:
        return self._sessions.setdefault(trace_id, ScheduleSession())

    def scenario(self, scenario_name: str) -> dict[str, Any]:
        if scenario_name not in SCENARIOS:
            raise ToolExecutionError(f"unknown calendar scenario: {scenario_name}")
        return SCENARIOS[scenario_name]

    def _parse_dt(self, value: str) -> datetime:
        return datetime.fromisoformat(value).astimezone(UTC)

    def _format_local(self, when: datetime, offset_hours: int, zone: str) -> str:
        shifted = when + timedelta(hours=offset_hours)
        return f"{shifted:%Y-%m-%d %H:%M} {zone}"

    def solve_slots(self, scenario_name: str) -> dict[str, Any]:
        scenario = self.scenario(scenario_name)
        duration = timedelta(minutes=int(scenario["duration_minutes"]))
        cursor = self._parse_dt(str(scenario["work_day_start"]))
        limit = self._parse_dt(str(scenario["work_day_end"]))
        slots: list[dict[str, str]] = []
        while cursor + duration <= limit:
            candidate_end = cursor + duration
            if self._is_free_for_all(scenario, cursor, candidate_end):
                slots.append(
                    {
                        "start": cursor.isoformat(),
                        "end": candidate_end.isoformat(),
                        "summary": self._slot_summary(scenario, cursor),
                    }
                )
            cursor += timedelta(minutes=30)
        return {"scenario": scenario_name, "slots": slots}

    def _is_free_for_all(self, scenario: dict[str, Any], start: datetime, end: datetime) -> bool:
        for participant in scenario["participants"]:
            for busy_start, busy_end in participant["busy"]:
                busy_start_dt = self._parse_dt(busy_start)
                busy_end_dt = self._parse_dt(busy_end)
                if start < busy_end_dt and end > busy_start_dt:
                    return False
        return True

    def _slot_summary(self, scenario: dict[str, Any], start: datetime) -> str:
        parts = []
        for participant in scenario["participants"]:
            local = self._format_local(
                start,
                int(participant["offset_hours"]),
                str(participant["time_zone"]),
            )
            parts.append(
                f"{participant['name']}: {local}"
            )
        return " | ".join(parts)

    def draft_proposal(self, scenario_name: str) -> dict[str, str]:
        slot_result = self.solve_slots(scenario_name)
        if not slot_result["slots"]:
            raise ToolExecutionError("no meeting window satisfies the requested constraints")
        first = slot_result["slots"][0]
        scenario = self.scenario(scenario_name)
        body = (
            f"Draft proposal only — not invited.\n\n"
            f"Meeting: {scenario['title']}\n"
            f"Best slot: {first['start']} to {first['end']}\n"
            f"Participant local times: {first['summary']}"
        )
        return {"scenario": scenario_name, "proposal_body": body}

    def send_invite(self, trace_id: str, scenario_name: str) -> dict[str, str]:
        session = self._session(trace_id)
        if scenario_name in session.invites:
            raise ToolExecutionError("invite already created for this mock session")
        slot_result = self.solve_slots(scenario_name)
        if not slot_result["slots"]:
            raise ToolExecutionError("no meeting window satisfies the requested constraints")
        first = slot_result["slots"][0]
        session.invites.append(scenario_name)
        return {
            "scenario": scenario_name,
            "status": "invite-staged-mock",
            "slot": f"{first['start']} to {first['end']}",
        }


class BaseTool:
    input_model: type[BaseModel]
    output_model: type[BaseModel]

    def __init__(
        self,
        *,
        name: str,
        description: str,
        input_model: type[BaseModel],
        output_model: type[BaseModel],
        risk_level: RiskLevel = RiskLevel.LOW,
        requires_approval: bool = False,
        side_effects: list[str] | None = None,
    ) -> None:
        self.input_model = input_model
        self.output_model = output_model
        self.capability = ToolCapability(
            name=name,
            description=description,
            input_schema=input_model.model_json_schema(),
            output_schema=output_model.model_json_schema(),
            risk_level=risk_level,
            requires_approval=requires_approval,
            side_effects=side_effects or [],
        )

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        raise NotImplementedError

    def invoke(self, arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        payload = self.input_model.model_validate(arguments)
        result = self.execute(payload, context)
        return result.model_dump()


class ScenarioInput(BaseModel):
    scenario: str = "team-sync"


class SlotItem(BaseModel):
    start: str
    end: str
    summary: str


class SlotsOutput(BaseModel):
    scenario: str
    slots: list[SlotItem]


class ProposalOutput(BaseModel):
    scenario: str
    proposal_body: str


class InviteOutput(BaseModel):
    scenario: str
    status: str
    slot: str


class KnowledgeInput(BaseModel):
    query: str


class KnowledgeOutput(BaseModel):
    answer: str


class SolveSlotsTool(BaseTool):
    def __init__(self, service: MockCalendarService) -> None:
        super().__init__(
            name="solve_availability",
            description="Find candidate meeting slots for a mocked scenario.",
            input_model=ScenarioInput,
            output_model=SlotsOutput,
        )
        self.service = service

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        parsed = ScenarioInput.model_validate(payload)
        return SlotsOutput(**self.service.solve_slots(parsed.scenario))


class DraftProposalTool(BaseTool):
    def __init__(self, service: MockCalendarService) -> None:
        super().__init__(
            name="draft_meeting_proposal",
            description="Draft a meeting proposal without creating invites.",
            input_model=ScenarioInput,
            output_model=ProposalOutput,
        )
        self.service = service

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        parsed = ScenarioInput.model_validate(payload)
        return ProposalOutput(**self.service.draft_proposal(parsed.scenario))


class SendInviteTool(BaseTool):
    def __init__(self, service: MockCalendarService) -> None:
        super().__init__(
            name="stage_meeting_invite",
            description="Stage a mocked invite only after approval.",
            input_model=ScenarioInput,
            output_model=InviteOutput,
            risk_level=RiskLevel.HIGH,
            requires_approval=True,
            side_effects=["mock calendar invite"],
        )
        self.service = service

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        parsed = ScenarioInput.model_validate(payload)
        return InviteOutput(**self.service.send_invite(context.trace_id, parsed.scenario))


class RepoKnowledgeTool(BaseTool):
    def __init__(self) -> None:
        super().__init__(
            name="repo_knowledge",
            description="Explain the mocked scheduling workflow and guardrails.",
            input_model=KnowledgeInput,
            output_model=KnowledgeOutput,
        )

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        return KnowledgeOutput(
            answer=(
                "Calendar Meeting Scheduling Agent solves mocked availability windows, "
                "drafts proposals, and never stages invites without explicit approval."
            )
        )


class FailingTool(BaseTool):
    def __init__(self) -> None:
        super().__init__(
            name="failing_tool",
            description="Tool used by tests to simulate failures.",
            input_model=KnowledgeInput,
            output_model=KnowledgeOutput,
        )

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        raise ToolExecutionError("simulated tool failure")


class SlowTool(BaseTool):
    def __init__(self, delay_seconds: float) -> None:
        super().__init__(
            name="slow_tool",
            description="Tool used by tests to simulate timeouts.",
            input_model=KnowledgeInput,
            output_model=KnowledgeOutput,
        )
        self.delay_seconds = delay_seconds

    def execute(self, payload: BaseModel, context: ToolContext) -> BaseModel:
        import time

        time.sleep(self.delay_seconds)
        return KnowledgeOutput(answer="slow tool completed")


def build_default_tools() -> dict[str, BaseTool]:
    service = MockCalendarService()
    tools: list[BaseTool] = [
        SolveSlotsTool(service),
        DraftProposalTool(service),
        SendInviteTool(service),
        RepoKnowledgeTool(),
    ]
    return {tool.capability.name: tool for tool in tools}
