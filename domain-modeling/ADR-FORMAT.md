# ADR Format

ADRs live in `docs/adr/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc.

Create the `docs/adr/` directory lazily: only when the first ADR is needed.

## Template

```md
# {Short title of the decision}

**Solves:** {One sentence in plain words: what the decision solves.}

{1-3 sentences: what's the context, what did we decide, and why.}
```

That's it. An ADR can be the Solves statement and a single paragraph. The value is in recording *that* a decision was made and *why*, not in filling out sections.

The **Solves** statement tells a reader who opens the ADR what it is for, before they read it. It is one sentence under the title, above any status line. It says what is better after the decision and, where that helps, what was wrong before, in words that a reader outside the current work understands. How the decision achieves it stays in the text below, so the statement names the outcome and leaves the mechanism and the names of types and functions to the decision. For example: "A hand edit of the configuration file takes effect at once, where the next change made in the application undid it without notice." When you edit an ADR that has no Solves statement, add one.

Source every reason: it is what the user said, or what the code, docs, or a lookup you name show. When the context cites how other tools or users behave, name where that comes from, or ask the user before writing it as fact.

## Roadmap

When the project has a `ROADMAP.md` ([format](./ROADMAP-FORMAT.md)), an ADR and the roadmap point at each other.

- The ADR names the roadmap problems it should solve in a section `## Problems this ADR should solve`, above its context: their ids with a link to the roadmap. While its decision does not solve one of them yet, the section says which one and why.
- The roadmap's table gets a row for the ADR in the same change, and loses the "None yet" row of each problem the ADR takes over.
- The Solves statement stays one sentence in plain words. The ids say which listed problems it covers.

## Optional sections

Only include these when they add genuine value. Most ADRs won't need them.

- **Status** frontmatter (`proposed | accepted | accepted, implemented | deprecated | superseded by ADR-NNNN`): useful when decisions are revisited
- **Considered Options**: only when the rejected alternatives are worth remembering
- **Consequences**: only when non-obvious downstream effects need to be called out

## Numbering

Scan `docs/adr/` and `docs/adr/archive/` for the highest existing number and increment by one.

## Archiving

A completed ADR moves to `docs/adr/archive/`, so the active folder holds only the decisions still being built. An implemented ADR in the archive still applies. Wherever a project tells agents to read its ADRs before changing behavior, it says that the archive counts too.

An ADR is completed when it is superseded or fully implemented. Verify implementation against the code, claim by claim, because status lines lag behind the code. Sort the ambiguous cases like this:

- An ADR whose mechanism the code has replaced is superseded by the ADR that replaced it, even when its status line does not say so.
- An ADR that is implemented except for one point where the code deliberately differs is completed. Record the difference in a note under its status line.
- An ADR with an open part, whether deferred, proposed, or not yet built, stays active.

Present the list of ADRs to archive, and the ambiguous cases, to the user before moving anything.

Move each file with `git mv` and keep its number and slug, so citations by number in code and docs stay valid. Set the status line to `accepted, implemented` or `superseded by ADR-NNNN`, and add one to an archived ADR that has none.

When the project has a `ROADMAP.md`, update it in the same change: mark the problems the implemented ADR solved, and set the ADR's status in the roadmap's table.

Moving a file breaks the relative links into it and the relative links out of it. Rewrite them in one pass that resolves each link against its file's location before the move. A rewrite that maps old paths to new paths is not idempotent, so a second run corrupts the links it already fixed. Finish with a separate read-only check that resolves every relative link from its file's current location, and expect zero broken links.

## When to offer an ADR

All three of these must be true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will look at the code and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If a decision is easy to reverse, skip it: you'll just reverse it. If it's not surprising, nobody will wonder why. If there was no real alternative, there's nothing to record beyond "we did the obvious thing."

### What qualifies

- **Architectural shape.** "We're using a monorepo." "The write model is event-sourced, the read model is projected into Postgres."
- **Integration patterns between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target. Not every library: just the ones that would take a quarter to swap out.
- **Boundary and scope decisions.** "Customer data is owned by the Customer context; other contexts reference it by ID only." The explicit no-s are as valuable as the yes-s.
- **Deliberate deviations from the obvious path.** "We're using manual SQL instead of an ORM because X." Anything where a reasonable reader would assume the opposite. These stop the next engineer from "fixing" something that was deliberate.
- **Constraints not visible in the code.** "We can't use AWS because of compliance requirements." "Response times must be under 200ms because of the partner API contract."
- **Rejected alternatives when the rejection is non-obvious.** If you considered GraphQL and picked REST for subtle reasons, record it; otherwise someone will suggest GraphQL again in six months.
