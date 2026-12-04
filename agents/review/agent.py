"""Review: checks the answers against the request, the spec and the city's rules, on the city's dbt models.

The agent gets everything in its first message: the request, the spec, the answers, the code that made
them, the city's rules, the checklist and a catalog of the models. Two tools: `query` to recompute a number on the
built models (which already apply the rules), and `write_review` to save the verdict, which ends the
run. No file tools and no shell: it does not explore, so it spends few turns.
"""

import sys
from pathlib import Path

from agno.agent import Agent
from pydantic import ValidationError

from factory import llm
from factory.contracts import Finding, Review

HERE = Path(__file__).parent
RULES = HERE.parent / "rules.md"  # the city's rules from the interviews, shared by every station
CHECKLIST = HERE / "checklist.md"  # the mistakes to check for in every review
sys.path.insert(0, str(HERE.parent))
from city_dbt import DBT, prepare, query_tool  # noqa: E402 - agents/ is not a package
from finish import finish  # noqa: E402
from leuven_catalog import catalog  # noqa: E402

# The message the agent gets. Yours to change, as long as the agent ends up writing output/review.json.
TASK = """Review the answers with one call to write_review, as your instructions say."""


def write_review_tool(ws: Path):
    def write_review(verdict: str, findings: list[Finding], summary: str = "") -> str:
        """Save the review as output/review.json. verdict: "approve" or "request_changes". findings:
        one per problem that makes a number or a key in answers.json wrong or missing, with the
        question (Q1 ...), the severity (blocker, major or minor) and a message that names the rule
        and the line of code. Returns OK (and the run ends), or why it was not saved."""
        try:
            review = Review.model_validate({"verdict": verdict, "findings": findings, "summary": summary})
        except ValidationError as exc:
            return f"Not saved:\n{exc}"
        (ws / "output" / "review.json").write_text(review.model_dump_json(indent=2))
        return finish("OK")  # ends the run, unless LINE_SUMMARY=1
    return write_review


def code(ws: Path) -> str:
    """The code that made the answers: the answers model when implement answered through the dbt
    project, else every .py and .sql file in output/ outside the dbt project."""
    out = ws / "output"
    files = [f for f in sorted(out.rglob("*")) if f.suffix in {".py", ".sql"}
             and DBT.name not in f.relative_to(out).parts[:1]]
    answers_sql = ws / DBT / "models" / "answers.sql"
    if answers_sql.is_file():
        files.insert(0, answers_sql)
    return "\n\n".join(f"### {f.relative_to(ws)}\n```\n{f.read_text()}\n```" for f in files) or "(no code found)"


def _read(path: Path) -> str:
    return path.read_text() if path.is_file() else f"({path.name} is missing)"


def instructions(ws: Path) -> str:
    # The code is read before prepare(): when the dbt project still has to be put in place (a
    # benchmark case), its placeholder answers model is not the code under review.
    return "\n\n".join([
        (HERE / "instructions.md").read_text(),
        RULES.read_text(),
        "## Checklist\n\n" + CHECKLIST.read_text(),
        "## The models (built, in output/dbt)\n\n" + catalog(ws),
        "## The request (input/issue.md)\n\n" + _read(ws / "input" / "issue.md"),
        "## The spec (input/spec.json)\n\n" + _read(ws / "input" / "spec.json"),
        "## The answers (output/answers.json)\n\n" + _read(ws / "output" / "answers.json"),
        "## The code that made them\n\n" + code(ws),
    ])


def build(workspace):
    text = instructions(workspace)
    prepare(workspace)
    return Agent(
        model=llm.model(None),
        instructions=text,
        tools=[query_tool(workspace), write_review_tool(workspace)],
        tool_call_limit=12,
        telemetry=False,
    )
