---
applyTo: "**"
---

# Code House Standards

The criteria the Reviewer audits every change against, in any language. Apply them while writing, because a violation comes back as a review finding. A language standards file, such as [`rust-standards.instructions.md`](../rust-standards/rust-standards.instructions.md), adds the rules specific to its language.

## Code

- Derive each result once, and parse, don't validate, at boundaries — classify inputs once into typed domain data, and reuse a derived result instead of repeating a lookup or scan per element of a loop, or copying a calculation another function owns — so each fact has one source and work stays linear.
- Align readability with performance on hot paths — design the data layout first (data dominates), push conditionals up to callers and tight loops down onto contiguous data, and keep steady-state zero allocation via borrowing, streaming, or reused buffers. Never buy brevity with per-tick allocations or redundant traversals.
- Isolate each new feature behind a clear interface — its state, rules, and steps in one place that callers reach through a few named entry points, not spread across the code paths it touches — so it can be understood, tested, changed, or removed on its own.
- Keep each function, type, and field to its own concern. An operation returns what its own work produces, such as the facts of what a mutation changed, from the same walk that changes them. A type stores the state of its own job. A caller that needs something for another concern, such as an animation that follows a moved item, derives it through a query. A return value, field, or parameter added because one caller needed it at hand ties the operation to that caller's concern.
- Build only what something needs today (YAGNI) — a message, event, option, or mechanism without a current consumer is left out and at most named as a follow-up; a format may stay open for refinement without building the refinement.
- Think hard before adding a dependency — a new import of another module's type, a crate, or a workspace dependency. Check whether the module should know about it at all, whether an existing type or crate already serves, and whether it points in the right direction between layers, and state why it is needed, so every coupling is deliberate and modules stay replaceable.
- Handle the unusual case first in a function and return early, so the function ends on its usual path.

## Tests

- Write a test only when it pins a decision that can silently go wrong: a rule, an ordering, or a branch with counter-intuitive or exceptional semantics. A plain mapping, constructor, empty case, a re-check of ordinary behavior, or a restatement of the code in assertions gets no test, and an existing one is reported for deletion.
- A test asserts behavior, not a snapshot, can fail, and sits where the repository keeps tests of its kind.
- A concurrency or ordering problem gets a test that goes red on it before any fix.

## Comments

- Write for a reader new to the code: full sentences that name their subject, one idea per sentence, and no chains of clauses joined by colons or semicolons. Define every project term at first use or link to where it is defined. Spell out a term that is only familiar from the current work ("drawn", "re-base", "spare placement"), and give a lone abstract word ("invariant", "safety", "cleanup") the words that say which one ("lock-ordering invariant", "cancel safety").
- Every sentence carries a reason, a constraint, or a hazard. Length follows what the reader needs, and shorter never means compressed. Only an involved algorithm gets more than a few sentences.
- The first sentence states the point as a conclusion, what the code achieves or what breaks without it, not the facts that lead there.
- Build a comment from the names the surrounding code shows, and add at most one concept it does not show.
- Leave out what the reader does not need at that line:
  - the intermediate steps of the reasoning,
  - every fact the code already shows, such as an echoed signature or a narration of the next statement, including what follows from the signature, such as a consequence of a parameter's type,
  - a precondition that the code asserts and its callers already meet,
  - a mechanism the line does not depend on,
  - a qualifier that has no alternative there or that the code does not use, such as "the cache of the server" where the server has only one cache.

  A reader who needs such a detail can look it up, so a simple function's doc ends after its first sentence.
- A function always does something, so its doc opens with the verb for what a call does: it computes, checks, creates, moves, or, for a simple data transformation, returns. A noun phrase such as "The changes that …" describes a value and fits a constant. An opening about a parameter, such as "`empty` tells whether …", misses what the call does.
- A declaration's doc says what the item is for. What other code does with it is said where that code is.
- Document why each new type, non-trivial function, or unexpected step exists, so a reader can judge whether it still earns its place. The first sentence names the question the explanation answers, such as why a type needs two modes. For a type, the next sentences name the case no existing type distinguishes and the callers that need it. For a function, they name the reason behind each choice a reader would not expect.
- When an ADR or the glossary holds the reasoning, the comment links it, such as "(ADR 0029)", and stays a line or two.
- A comment explains the code, never the change. A contrast with a design the reader cannot see ("owned outright rather than mutex-guarded", "a compile error instead of a runtime check") becomes the reason the code is as it is, and a comment whose whole content is that the code changed ("previously X", "now does Z", "replaces the old …") is removed, because git and the ADR's context section hold that. History that carries a reason stays: a dated measurement behind a constant, a rejected alternative that stops a reader from "fixing" a subtlety, a `TODO`, or an open `Architecture:` question.
- A comment that is both needless and uninformative is removed, not rewritten.

