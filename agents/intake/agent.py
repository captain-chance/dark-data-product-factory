"""Intake: turns the request into a spec that says how to answer each question."""

from pathlib import Path

from factory.agent import _load, base_agent
from factory.contracts import json_schema

HERE = Path(__file__).parent

# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = f"""The request and the data catalog are in your instructions. Write output/spec.json in this format:

{json_schema("spec")}

One entry in "questions" per numbered question of the request, with its id (Q1, Q2, ...).
Set "status" to "ready" when the data can answer every question."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one gives an overview of the data in one call. It needs the workspace, so it is made inside
# a function that gets it.
# def list_tables_tool(workspace):
#     def list_tables() -> str:
#         """List the tables in data/ with their columns."""
#         return "\n".join(f"{f.stem}: {f.open().readline().strip()}" for f in sorted((workspace / "data").glob("*.csv")))
#     return list_tables


def catalog(workspace) -> str:
    """Every table in data/ as run_sql sees it: columns with types, row count and 3 sample rows."""
    con = _load(workspace)  # the same loader as run_sql, so names and types match
    parts = []
    for (table,) in con.execute("select table_name from information_schema.tables order by 1").fetchall():
        cols = con.execute(f'describe "{table}"').fetchall()
        rows = con.execute(f'select count(*) from "{table}"').fetchone()[0]
        # a fixed random sample: the first rows are often edge cases (night hours with 0 counts)
        sample = con.execute(f'select * from "{table}" using sample reservoir(3 rows) repeatable (1)').fetchall()
        parts.append("\n".join([f"### {table} ({rows} rows)", ", ".join(f'"{c[0]}" {c[1]}' for c in cols),
                                "Sample rows:", " | ".join(c[0] for c in cols),  # ' | ' as run_sql: values hold commas
                                *(" | ".join(map(str, r)) for r in sample)]))
    return "\n\n".join(parts)


def build(workspace):
    issue = workspace / "input" / "issue.md"
    return base_agent(
        workspace,
        # Who the agent is and how it works, the city's rules (shared by every station), then what this
        # run needs: the data catalog and the request. Both are read here, so the model spends no turns on them.
        instructions="\n\n".join([
            (HERE / "instructions.md").read_text(),
            (HERE.parent / "rules.md").read_text(),
            "# Data catalog\n\nThe tables in data/, as run_sql sees them: columns, row count, 3 sample rows.\n\n"
            + catalog(workspace),
            "# The request\n\n" + (issue.read_text() if issue.exists() else "(input/issue.md is missing)"),
        ]),
        # skills=[HERE / "skills" / "leuven-rules"],   # a folder with a SKILL.md (name + description on top)
        # tools=[list_tables_tool(workspace)],           # functions or Agno toolkits
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
