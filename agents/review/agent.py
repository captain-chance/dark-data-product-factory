"""Review: checks the answers and the code before they go back to the requester."""

import sys
from pathlib import Path

from pydantic import ValidationError

from factory.agent import base_agent
from factory.contracts import Review, json_schema

HERE = Path(__file__).parent
RULES = HERE.parent / "rules.md"  # the city's rules from the interviews, shared by every station
sys.path.insert(0, str(HERE.parent))
from city_dbt import prepare, query_tool  # noqa: E402 - agents/ is not a package
from finish import finish  # noqa: E402
from leuven_catalog import catalog  # noqa: E402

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


def build(workspace):
    prepare(workspace)  # the city's dbt models, built in output/dbt (already there after implement)
    agent = base_agent(
        workspace,
        instructions="\n\n".join([
            (HERE / "instructions.md").read_text(),
            RULES.read_text(),
            "## Checklist\n\n" + (HERE / "checklist.md").read_text(),
            "## The models (built, in output/dbt)\n\n" + catalog(workspace),
        ]),
        tools=[write_review_tool(workspace), query_tool(workspace)],
    )
    # a 429 from the provider ends the run: retry after 5, 10, 20 s
    agent.retries, agent.delay_between_retries, agent.exponential_backoff = 3, 5, True
    return agent
