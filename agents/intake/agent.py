"""Intake: turns the request into a spec that says how to answer each question.

The agent gets the request, the city's rules and a catalog of what exists (the dbt models and the raw
tables) in its first message, and two tools: run_sql to check a name or a range in the raw data, and
write_spec to save a spec that is valid against the contract. No file tools: it does not have to
explore the data to learn what is there, so it spends few turns.
"""

import sys
from pathlib import Path

from agno.agent import Agent
from pydantic import ValidationError

from factory import llm
from factory.agent import sql_tool
from factory.contracts import Spec, json_schema

HERE = Path(__file__).parent
RULES = HERE.parent / "leuven-rules.md"  # the city's rules from the interviews, shared by every station
sys.path.insert(0, str(HERE.parent))
from leuven_catalog import catalog  # noqa: E402 - agents/ is not a package

# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = """Write the spec for the request with write_spec, as your instructions say."""


def write_spec_tool(ws: Path):
    def write_spec(spec: str) -> str:
        """Save the spec (a JSON object in the spec format) as output/spec.json. Returns OK, or why
        the JSON does not fit the format."""
        try:
            Spec.model_validate_json(spec)
        except ValidationError as exc:
            return f"Not saved, the spec does not fit the format:\n{exc}"
        (ws / "output").mkdir(exist_ok=True)
        (ws / "output" / "spec.json").write_text(spec)
        return "OK"
    return write_spec


def instructions(ws: Path) -> str:
    return "\n\n".join([
        (HERE / "instructions.md").read_text(),
        "## The spec format\n\n" + json_schema("spec"),
        RULES.read_text(),
        "## What exists: the city's dbt models and the raw tables\n\n" + catalog(ws),
        "## The request (input/issue.md)\n\n" + (ws / "input" / "issue.md").read_text(),
    ])


def build(workspace):
    return Agent(
        model=llm.model(None),
        instructions=instructions(workspace),
        tools=[sql_tool(workspace), write_spec_tool(workspace)],
        tool_call_limit=15,
        telemetry=False,
    )
