from __future__ import annotations

import re
from collections.abc import Iterable

from .models import ModelDecision, StepRecord, ToolCapability


def _scenario_from_prompt(prompt: str) -> str:
    known = re.search(r"(team-sync|no-overlap)", prompt, flags=re.IGNORECASE)
    if known:
        return known.group(1).lower()
    generic = re.search(r"for\s+([\w-]+)", prompt, flags=re.IGNORECASE)
    if generic:
        return generic.group(1).lower()
    return "team-sync"


class FakeDeterministicModel:
    def next_decision(
        self,
        prompt: str,
        steps: list[StepRecord],
        capabilities: Iterable[ToolCapability],
    ) -> ModelDecision:
        if steps:
            last = steps[-1]
            if last.tool_name == "repo_knowledge":
                return ModelDecision(
                    kind="final",
                    rationale="repo explanation ready",
                    final_answer=str(last.tool_output["answer"]),
                )
            if last.tool_name == "solve_availability":
                slots = last.tool_output["slots"]
                if not slots:
                    return ModelDecision(
                        kind="final",
                        rationale="no slots available",
                        final_answer="No meeting slot satisfied the requested constraints.",
                    )
                return ModelDecision(
                    kind="final",
                    rationale="availability solved",
                    final_answer=(
                        f"Found {len(slots)} candidate slot(s). Best option: {slots[0]['start']} "
                        f"to {slots[0]['end']} ({slots[0]['summary']})."
                    ),
                )
            if last.tool_name == "draft_meeting_proposal":
                return ModelDecision(
                    kind="final",
                    rationale="proposal drafted",
                    final_answer=str(last.tool_output["proposal_body"]),
                )
            if last.tool_name == "stage_meeting_invite":
                return ModelDecision(
                    kind="final",
                    rationale="mock invite staged",
                    final_answer=(
                        f"Invite staged in the mock calendar for {last.tool_output['slot']}."
                    ),
                )

        lowered = prompt.lower()
        if "purpose" in lowered or "what is this repo" in lowered or "explain" in lowered:
            return ModelDecision(
                kind="tool",
                rationale="return grounded repository purpose",
                tool_name="repo_knowledge",
                arguments={"query": prompt},
            )
        scenario = _scenario_from_prompt(prompt)
        if "invite" in lowered or "send" in lowered:
            return ModelDecision(
                kind="tool",
                rationale="staging an invite requires approval",
                tool_name="stage_meeting_invite",
                arguments={"scenario": scenario},
            )
        if "draft" in lowered or "proposal" in lowered:
            return ModelDecision(
                kind="tool",
                rationale="draft a meeting proposal",
                tool_name="draft_meeting_proposal",
                arguments={"scenario": scenario},
            )
        return ModelDecision(
            kind="tool",
            rationale="solve mocked availability",
            tool_name="solve_availability",
            arguments={"scenario": scenario},
        )
