# ROADMAP.md Format

`ROADMAP.md` lives at the repo root, next to `GLOSSARY.md`. It lists the problems the project has to solve and the ADRs that should solve them. It is a running document: it grows as problems are named, and it keeps the solved ones.

## Structure

```md
# Roadmap

{One or two sentences: what the document lists and how it is kept.}

## Problem statements

### P3: {What is wanted, as a short statement}

- **Wanted:** {What the project should be able to do, or what should hold.}
- **Today:** {What stands in the way now.}
- **Source:** {date}, {where the problem was named}.

### P2: {What is wanted} (partly solved)

- **Wanted:** …
- **Today:** …
- **Solved so far:** {date}, {what is solved and by what}. {What is still open.}
- **Source:** …

### P1: {What is wanted} (solved)

- **Wanted:** …
- **Before:** {What stood in the way.}
- **Solved:** {date}, by {what solved it, with a link to its ADR}.
- **Source:** …

## ADRs that should solve them

| ADR | Status | Should solve | What is open |
| --- | --- | --- | --- |
| [0007 {title}](docs/adr/0007-slug.md) | proposed | P2, P3 | {What its decision does not solve yet.} |
| None yet | | P4 | |

{Which problems depend on each other, so that one design has to solve them together.}
```

## Rules

- **State a problem as what the project should be able to do.** Derive it from the plans, the context sections of the ADRs, and the directions the project is heading in. A defect of the current code goes into "Today", as what stands in the way.
- **Give every problem a source and a date.** The source is a plan, an ADR with its section, or a design session. The date is the day the source named the problem, and it comes first in the line.
- **Put the newest problem on top.** A new problem takes the next id, and an id is never used again, so a reference such as "P3" stays valid.
- **Keep a solved problem and mark it.** Add "(solved)" to its heading, rename "Today" to "Before", and add a "Solved" line with the date and what solved it. While a part is still open, mark it "(partly solved)" with a "Solved so far" line. Check the code before marking, because an ADR's status line lags behind it.
- **Write in the glossary's terms, and name the thing you mean.** A general word such as "part" or "component" gets the words that say which one.
- **List every ADR against the problems it should solve.** A problem that no ADR covers gets a "None yet" row. "What is open" says which of its problems an ADR's decision does not solve yet.
- **Name the problems that depend on each other** below the table, because a design has to solve those together.
- **Keep it short.** One to three sentences for each "Wanted" and "Today".
