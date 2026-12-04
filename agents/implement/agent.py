"""Implement: answers the questions of the spec from the data, through the city's dbt project.

The city's rules are tested dbt models in agents/dbt. build() puts that project in the workspace
at output/dbt and builds it, before the model sees a token. The agent gets the request, the spec and
a catalog of the models in its instructions, and two tools: `query` to look at the built models and
`build_answers` to write the answers model, build it and write answers.json from it. No file tools:
everything it needs is in its first message, so it spends its turns on the answer, not on reading.
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from agno.agent import Agent

from factory import llm

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from finish import finish  # noqa: E402 - agents/ is not a package
from leuven_catalog import catalog  # noqa: E402

DBT_PROJECT = HERE.parent / "dbt"        # the city's definitions as tested dbt models
RULES = HERE.parent / "rules.md"         # the city's rules, shared by every station
DBT = Path("output") / "dbt"             # where the line delivers it, relative to the workspace

# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions of the request with one call to build_answers, as your instructions say."""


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
        """Run a DuckDB SQL query on the built models (each model is a table, e.g. SELECT * FROM
        parking_hours LIMIT 5). Use it to check a value or a name, not to explore."""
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


def with_refs(sql: str) -> str:
    """A model named without ref() after FROM or JOIN gets {{ ref() }}. Without it dbt does not know
    answers depends on that model: a fresh build (the organisers' rebuild) may run answers first and
    fail, and the models behind answers would not count for governance."""
    ctes = {m.lower() for m in re.findall(r"\b(\w+)\s+as\s*\(", sql, flags=re.IGNORECASE)}  # names the SQL defines itself
    models = [f.stem for f in (DBT_PROJECT / "models").glob("*.sql") if f.stem != "answers" and f.stem not in ctes]
    pattern = r"\b(from|join)(\s+)(" + "|".join(models) + r")\b(?!\s*\()"
    return re.sub(pattern, lambda m: f"{m.group(1)}{m.group(2)}{{{{ ref('{m.group(3)}') }}}}", sql, flags=re.IGNORECASE)


def build_answers_tool(ws: Path):
    def build_answers(sql: str) -> str:
        """Write `sql` as the dbt model output/dbt/models/answers.sql, build it with its tests, write
        output/answers.json from it and check its shape against the request. `sql` selects the columns
        question, key and value, from the models with {{ ref('model') }}. Returns the answers and OK
        (and the run ends), or what to fix."""
        from factory.answers import shape_problems, template

        (ws / DBT / "models" / "answers.sql").write_text(with_refs(sql).strip() + "\n")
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
        if problems:
            return json.dumps(answers, indent=1) + "\n\n" + "\n".join(problems)
        return finish(json.dumps(answers, indent=1) + "\n\nOK")  # ends the run, unless LINE_SUMMARY=1
    return build_answers


def instructions(ws: Path) -> str:
    parts = [(HERE / "instructions.md").read_text(),
             RULES.read_text(),
             "## The models (built, in output/dbt)\n\n" + catalog(ws),
             "## The request (input/issue.md)\n\n" + (ws / "input" / "issue.md").read_text()]
    if (ws / "input" / "spec.json").is_file():
        parts.append("## The spec (input/spec.json)\n\n" + (ws / "input" / "spec.json").read_text())
    if (ws / "input" / "feedback.md").is_file():
        parts.append("## Your previous answers were sent back\n\n" + (ws / "input" / "feedback.md").read_text())
    return "\n\n".join(parts)


def build(workspace):
    prepare(workspace)
    return Agent(
        model=llm.model(None),
        instructions=instructions(workspace),
        tools=[query_tool(workspace), build_answers_tool(workspace)],
        tool_call_limit=20,
        telemetry=False,
        # a 429 from the provider ends the run, and a station that ends scores 0: retry after 5, 10, 20 s
        retries=3, delay_between_retries=5, exponential_backoff=True,
    )
