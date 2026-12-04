"""Review: checks the answers and the code before they go back to the requester."""

from pathlib import Path

from factory.agent import base_agent
from factory.contracts import json_schema

HERE = Path(__file__).parent
RULES = HERE.parent / "rules.md"  # the city's rules from the interviews, shared by every station

# The message the agent gets. Yours to change, as long as the agent ends up writing output/review.json.
TASK = f"""Review the answers in output/answers.json and the code in output/ that produced them,
against the spec in input/spec.json and the request in input/issue.md.

Write output/review.json in this format:

{json_schema("review")}

Request changes only for problems that make an answer wrong or missing."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one hands the reviewer a checklist of the mistakes your benchmark keeps finding (write it
# yourself, in checklist.md next to this file). Instructions or a skill can carry it too.
def checklist() -> str:
    """The mistakes to check for in every review, one per line."""
    return (HERE / "checklist.md").read_text()


def build(workspace):
    agent = base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text() + "\n\n" + RULES.read_text(),
        tools=[checklist],
    )
    # a 429 from the provider ends the run: retry after 5, 10, 20 s
    agent.retries, agent.delay_between_retries, agent.exponential_backoff = 3, 5, True
    return agent
