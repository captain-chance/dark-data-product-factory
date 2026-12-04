"""Review: checks the answers and the code before they go back to the requester."""

import sys
from pathlib import Path

from pydantic import ValidationError

from factory.agent import base_agent
from factory.contracts import Review, json_schema

HERE = Path(__file__).parent
RULES = HERE.parent / "rules.md"  # the city's rules from the interviews, shared by every station
sys.path.insert(0, str(HERE.parent))
from finish import finish  # noqa: E402 - agents/ is not a package

# The message the agent gets. Yours to change, as long as the agent ends up writing output/review.json.
TASK = f"""Review the answers in output/answers.json and the code in output/ that produced them,
against the spec in input/spec.json and the request in input/issue.md.

Give your review with one call to write_review, in this format:

{json_schema("review")}

Request changes only for problems that make an answer wrong or missing."""


def write_review_tool(ws: Path):
    def write_review(review: str) -> str:
        """Check `review` (JSON in the review format) and write it to output/review.json.
        Returns OK (and the run ends), or what to fix."""
        try:
            r = Review.model_validate_json(review)
        except ValidationError as exc:
            return f"not in the review format, fix it and call write_review again:\n{exc}"
        (ws / "output" / "review.json").write_text(r.model_dump_json(indent=2))
        return finish("OK")  # ends the run, unless LINE_SUMMARY=1
    return write_review


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one hands the reviewer a checklist of the mistakes your benchmark keeps finding (write it
# yourself, in checklist.md next to this file). Instructions or a skill can carry it too.
# def checklist() -> str:
#     """The mistakes to check for in every review, one per line."""
#     return (HERE / "checklist.md").read_text()


def build(workspace):
    return base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text() + "\n\n" + RULES.read_text(),
        tools=[write_review_tool(workspace)],
        # skills=[HERE / "skills" / "review-checklist"],  # a folder with a SKILL.md (name + description on top)
        # effort="low",                                   # let the model reason first: low, medium or high
        # max_tool_calls=40,                              # the run stops after this many tool calls
    )
