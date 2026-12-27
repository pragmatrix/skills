---
applyTo: "**"
---

# Code House Standards

The criteria the Reviewer audits every change against, in any language. A language standards file, such as [`rust-standards.instructions.md`](../rust-standards/rust-standards.instructions.md), adds the rules specific to its language. Each function a change modifies meets these standards in full instead of imitating surrounding code that does not. Functions the change leaves alone stay as they are.

## Code

- Keep a single source of truth. Parse, don't validate, at boundaries. Hoist lookups and scans out of loops, and call the function that owns a calculation instead of copying it.
- Avoid primitive obsession: each domain value, such as a file name or an amount in cents, has its own type that admits only valid values. A closed set of values is an enum. A bare primitive stays only where every value is valid and none can be mistaken for another kind.
- On hot paths, use data-oriented design, push ifs up and fors down, and keep zero steady-state allocation. Never trade per-tick allocations or extra traversals for brevity. A hot-path change states its acceptance criterion as a complexity bound or a benchmark result, because passing tests say nothing about complexity.
- For non-trivial work, settle the types and signatures, with stub bodies, before writing the implementations, because signatures constrain the implementations and expose ownership and error-handling problems early.
- Hide information. Each feature is a deep module behind a few named entry points, so it can be understood, tested, changed, or removed on its own. State a caller must carry is an opaque type named in the caller's terms, such as the batch. Internals never leak through a public alias, field, or parameter.
- Give each function, type, and field a single responsibility. A mutation returns the facts of its own change, computed in the same pass. Data that one caller needs for another concern comes from a query, not from an added return value, field, or parameter.
- Scope state to its lifetime, so no Temporary Field. State for one call, batch, or transaction is a local, passed through the signatures of the steps that fill and consume it. The exception is a reused hot-path buffer documented as such.
- Before adding a field, name who writes it, who clears it, and when it means nothing. A field that another party clears, or that holds only during one phase, belongs to that phase and not to the struct. The exception is a dirty or version flag, which a mutation sets and its consumer clears. Special cases for leftover values are the sign that it was put in the wrong place.
- YAGNI, no speculative generality: nothing without a current consumer, at most named as a follow-up. A format may stay open to extension without building the extension.
- Justify each new dependency (an import of another module's type, a crate, or a workspace dependency): is it needed, does an existing one already serve, and does it point the right way between layers? State the reason.
- Give each constant a provenance in its comment, after a first sentence that says what the constant limits or sets and in which unit. The provenance is the decision behind the value, reproducible, so another author arrives at the same value or knows what to repeat. It is one of these: a derivation from other values, a limit or name of a named format, standard, or dependency, a dated measurement with its conditions, the project owner's decision with its date, or an estimate, called one, with the bounds that hold it in place.
- Make a constant configurable when its value follows something that is likely to change within a few years, such as the memory of a computer, the usual size of a file, or an AI model. The constant then remains only as the default. A setting that weakens a protection comes only from the person who runs the program, such as their own settings file or a command-line flag, never from the files or requests the program processes.
- Use guard clauses, so the function ends on its usual path.

## Tests

- Test only a decision that can silently go wrong: a rule, an ordering, or a counter-intuitive branch. Trivial code (a mapping, constructor, empty case) and tautological tests that restate the code get no test, and an existing one is reported for deletion.
- Test behavior, not implementation or snapshots. Every test must be able to fail.
- A concurrency or ordering bug gets a test that goes red before any fix.

## Comments

- Write for a reader new to the code: full sentences that name their subject, one idea per sentence, no chains of clauses joined by colons or semicolons. Define every project term at first use or link it. Spell out session jargon ("re-base", "spare placement"), and qualify a lone abstract word ("lock-ordering invariant", not "invariant").
- For each sentence, name what its reader would do differently because of it. A sentence without an answer is deleted, or moves to the line it explains.
- A doc comment addresses a caller who cannot see the body: what they get, what they must do, and when it fails. How it works goes to the line that does it, and why the design is this way goes to the ADR.
- The first sentence of a doc says what the thing is or does for its user, and stands alone as its own paragraph. Lifetime, panics, and side effects follow it.
- Every type, function, and trait says in one short sentence why it is needed: the problem that its users would have without it. The sentence is left out only where the first one already makes the need obvious, as for a constructor or a getter. An item gets no doc at all when its meaning and its use are obvious from its name and signature, or from a body of a few lines that its reader can see. An item whose need can't be stated is a candidate for removal.
- Each doc is readable without the context of its module, because a diff shows it alone. It says what the item is about, even where the name of the file or module already shows it.
- A module's opening comment introduces its terms in reading order. The docs below it use only those terms, each linked, and the names in the signature.
- Explain a fact once, at the entry point a reader meets first, and link to it elsewhere.
- A comment inside a body states the intention: what the code protects or achieves, in one short sentence that a reader understands on the first read, without knowing the types and calls involved. "The renderer doesn't keep the image alive, the window does" is at that level. Which field holds which object, which call guarantees what, and which defaults apply is the proof, and the proof stays in the code. A second sentence is only for what breaks otherwise. The motivating incident stays out unless the rule looks far-fetched without it.
- Build a comment from the names the surrounding code shows, and add at most one concept it does not show.
- A function's doc opens with a verb (computes, checks, creates, returns), never a noun phrase or a sentence about a parameter.
- Document the contract, not the callers.
- Before reporting a change, list only the docs and signatures it touches, without the bodies, and rewrite each doc that does not make sense on its own. An author who sees the body does not notice what a doc leaves unexplained.
- When an ADR or the glossary holds the reasoning, link it, such as "(ADR 0029)", and stay at a line or two.
- No changelog comments: explain the code, not the change. A contrast with a design the reader cannot see becomes the reason the code is as it is, and "previously X", "now does Z", or "replaces the old …" is removed. History that carries a reason stays: a dated measurement, a rejected alternative that guards a subtlety (Chesterton's fence), a `TODO`, or an open `Architecture:` question.
