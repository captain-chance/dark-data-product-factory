# Dark data factory

A line of AI agents that turns a resident's question about Leuven into numbers. This glossary fixes
the words the stations and their docs use.

## Rules and definitions

**Rule**:
How the city counts something, as the data owners said it, in prose (for example: leave out every
Telraam hour with uptime below 0.5). The rules live in one shared file that every station reads.
_Avoid_: definition, city logic

**Definition**:
An executable, tested form of a rule, such as a dbt model or a tested function. A spec that names a
definition leaves the implementer nothing to misread.
_Avoid_: rule, metric

**Question definition**:
The part of a spec that says, for one question of the request, which data, filters and computation
give its answer.
_Avoid_: definition (on its own)

## Data

**Data catalog**:
A description of the tables a station can query: their names, columns, types, row counts and a few
sample rows. It is built from the data itself, so it always matches the data of that run.
_Avoid_: schema dump, table list

## Runs

**Turn**:
One response of the model in an agent run. A turn can hold several tool calls. Cost and time grow
with turns, because every turn sends the whole context again.
_Avoid_: step, round (a round is one pass of the line's rework loop)

**Tool call**:
One call from the model to a tool, such as a SQL query or a file write, within a turn.
_Avoid_: turn
