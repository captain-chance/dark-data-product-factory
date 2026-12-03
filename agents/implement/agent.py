"""Implement: answers the questions of the spec from the data, through the city's dbt project.

The city's rules are tested dbt models in agents/dbt. build() puts that project in the workspace
at output/dbt and builds it, before the model sees a token. The agent only writes the `answers`
model on top of it; the build_answers tool builds that model and writes answers.json from it, so the
answers and the delivered dbt project always agree.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from factory.agent import base_agent

HERE = Path(__file__).parent
RULES = HERE.parent / "leuven-rules.md"  # the city's rules from the interviews, shared by every station
DBT_PROJECT = HERE.parent / "dbt"        # the city's definitions as tested dbt models
DBT = Path("output") / "dbt"             # where the line delivers it, relative to the workspace

# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions in input/spec.json (the request is input/issue.md).

The city's definitions are already built as tested dbt models in output/dbt. Read
output/dbt/models/schema.yml first: it says what every model holds and which rules it applies.
Look at the models with the query tool (DuckDB SQL on the built tables, e.g.
SELECT * FROM telraam_hours LIMIT 5).

Then write output/dbt/models/answers.sql: one row per number, with the columns question ('Q1'),
key (the key in the answer format of input/issue.md, '' for a question with one number) and value.
Select from the models with {{ ref('model_name') }}. Only when no model has what a question needs,
read the CSV file directly: read_csv_auto('data/<table>.csv').

Call build_answers. It builds the answers model, runs its tests and writes output/answers.json
from it. Fix answers.sql until build_answers says OK.

If input/feedback.md exists, a reviewer sent your previous answers back: fix every finding."""


def _dbt(ws: Path, *args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    """Run dbt on the project in the workspace, from the workspace (paths to data/ are relative)."""
    dbt = str(Path(sys.executable).with_name("dbt"))
    return subprocess.run([dbt, *args, "--project-dir", str(DBT), "--profiles-dir", str(DBT)],
                          cwd=ws, capture_output=True, text=True, timeout=timeout, check=False)


def _tail(proc: subprocess.CompletedProcess, n: int = 3000) -> str:
    return (proc.stdout + proc.stderr)[-n:]


def prepare(ws: Path) -> None:
    """Put the dbt project in the workspace and build it. In a rework round it is already there."""
    if not (ws / DBT / "dbt_project.yml").is_file():
        shutil.copytree(DBT_PROJECT, ws / DBT, ignore=shutil.ignore_patterns("target", "logs", "*.duckdb*"))
        _dbt(ws, "build", "--quiet")


def query_tool(ws: Path):
    def query(sql: str, max_rows: int = 50) -> str:
        """Run a DuckDB SQL query on the built dbt models (tables days, weather_days, telraam_hours,
        parking_hours, residents_by_sector, cars_by_sector, resident_reports, answers)."""
        import duckdb

        con = duckdb.connect(str(ws / DBT / "leuven.duckdb"), read_only=True)
        try:
            cur = con.execute(sql)
            cols = [d[0] for d in cur.description or []]
            rows = cur.fetchmany(max_rows + 1)
        except Exception as exc:  # noqa: BLE001 - the error is the answer the agent needs
            return f"error: {exc}"
        finally:
            con.close()
        lines = [" | ".join(cols)] + [" | ".join(map(str, r)) for r in rows[:max_rows]]
        return "\n".join(lines) + (f"\n… more than {max_rows} rows" if len(rows) > max_rows else "")
    return query


def build_answers_tool(ws: Path):
    def build_answers() -> str:
        """Build output/dbt/models/answers.sql with its tests, write output/answers.json from it, and
        check its shape against the format in input/issue.md. Returns the answers and OK, or the problems."""
        from factory.answers import shape_problems, template

        build = _dbt(ws, "build", "--select", "answers")
        if build.returncode != 0:
            return "dbt build failed:\n" + _tail(build)
        show = _dbt(ws, "show", "--select", "answers", "--output", "json", "--limit", "100000", "--quiet")
        try:
            rows = json.loads(show.stdout)["show"]
        except (ValueError, KeyError):
            return "dbt show failed:\n" + _tail(show)
        answers: dict = {}
        for r in rows:
            if r.get("key") in (None, ""):
                answers[str(r["question"])] = r["value"]
            else:
                answers.setdefault(str(r["question"]), {})[str(r["key"])] = r["value"]
        (ws / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
        problems = shape_problems(answers, template((ws / "input" / "issue.md").read_text()))
        return json.dumps(answers, indent=1) + "\n\n" + ("\n".join(problems) if problems else "OK")
    return build_answers


def build(workspace):
    prepare(workspace)
    return base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text() + "\n\n" + RULES.read_text(),
        tools=[query_tool(workspace), build_answers_tool(workspace)],
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
