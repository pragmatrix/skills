---
applyTo: "**/*.rs"
---

# Rust House Standards

The criteria the Reviewer audits every Rust change against. Apply them while writing, because a violation comes back as a review finding. They build on [`code-standards.instructions.md`](../code-standards/code-standards.instructions.md), the standards for code in any language, and add what is specific to Rust.

## Simplicity

- **Simple in the sense of Rich Hickey's *Simple Made Easy*.** Simple means unbraided, not easy, and is judged on the artifact, not the construct. Complect none of the pairs his talk lists, and prefer his simplicity toolkit: values, functions, plain data, declarative rules or policy tables, and queues. An abstraction draws away from detail, so its callers need not know hidden state, call order, location, or policy.
- **Classify once with an exhaustive `match`.** An incoming enum or batch is classified once at the module boundary into typed domain fields, instead of repeated `matches!`, `==`, or `let ... else` passes over the same raw sequence, so the compiler catches new variants.
- **Remove Flag Argument.** A `bool` or `Option` parameter that changes what a function means, rather than supplying optional data, becomes intention-revealing functions over a shared core helper.
- **Pass and store only the facts used.** Narrow struct fields and parameters to what the owner reads, and honor every field of a struct passed to a method. A graph or storage query lives on the type that owns the data.
- **Keep orchestrators flat and state transitions local.** A coordinator is a Composed Method of named phases at one level of abstraction. Extract pure calculations freely, and keep state mutations visible, with no `&mut Vec` out-parameters, side-channel maps, or temporal coupling where one pass panics unless another ran first.
- **A return type holds only the outcomes its function can produce.** A function that chooses among outcomes returns an enum whose variants name what happens. `Option`, `Result`, and `bool` fit only when absence, failure, or a yes/no fact is the outcome itself. A shared enum with variants some caller can never receive is a finding.
- **A collection's type states what its contents are.** Use a set when entries are unique, a map when entries are found by a key, and an ordered variant (`BTreeSet`, `IndexSet`, `IndexMap`) when order carries meaning. A `Vec` that call sites keep unique with `contains`, or search by a key with `find`, is a finding even when the list is short, because every call site must keep the rule. This governs persistent state and data contracts. Inside a single call or hot loop, store associated data inline on a contiguous record instead of building temporary side-`HashMap`s or `HashSet`s.
- **A consequence of a mutation follows from the facts the mutation reports.** Resetting state that a change invalidates, for example, follows from what the change is or reports, never from comparing state before and after it.
- **A decision function decides, it does not select.** It takes the facts behind its decision and returns the choice, not the candidate values to pick from or a context it reads one fact from.
- **A change is simpler only if a future action gets easier**, such as localizing a change to one dimension, investigating a bug without recreating hidden state, changing a policy without touching plumbing, or replacing a component. Fewer files, modules, layers, or services, and added tests or type checks, are not simplicity. Say when a simpler design is less familiar, and when the complexity is inherent rather than incidental.

## Performance

- **Steady-state zero allocation.** On per-frame or inner-loop paths, stream results through iterators or `impl FnMut` callbacks, or reuse scratch buffers. Check cheap guards (`is_empty()`, dirty or version flags) before allocating or traversing.
- **Order-independent predicates over sort-and-mutate.** When a removal or filtering rule can be a direct predicate (such as checking ancestor state), evaluate it in one pass instead of collecting, sorting, and re-walking.
- **Recompute and diff once.** Gate derived traversals on whether their inputs changed since the previous step, and emit only actual changes across boundaries, so the caller never re-diffs them.

## Tests

- Beyond the Tests rules of `code-standards`, a test is added when the brief asks for tests, and a test that mirrors a neighbouring test file is reported for deletion.

## Comments

- Add rationale comments for non-obvious behavior, invariants, coordinate conversions, and architectural constraints. This is a standing user request, so no per-task request is needed. When changing commented code, keep its rationale current.
- Every newly added item (module, type, trait, function, constant) gets a doc whose first sentence says concretely what it is for.
- An `Option` whose `None` is not obvious from its name and type gets a short comment that says when it is `None`.
- A code comment is one or two plain sentences that name the cause and its effect. A doc comment paragraph stays within three lines at the repository's rustfmt `max_width` (100 columns by default). A rationale that a test pins names that test.
- A doc comment longer than two sentences opens with a one-sentence summary line in a paragraph of its own, as rustdoc expects.

## Structure

- Items that leave their module are plain `pub`, and the module declaration (`mod` or `pub mod`) alone decides how far they reach. A restricted modifier (`pub(crate)`, `pub(super)`) belongs only on an item inside a `pub mod` that must stay out of the external API, because inside a private module it repeats what the module enforces.
- A module named after its main type (`tool_host` for `ToolHost`) lives in `tool_host.rs`, with its helper submodules in `tool_host/`. A `lib.rs` or `mod.rs` holds only the crate or module documentation, the submodule declarations, the re-exports, and at most a few basic types its submodules share (messages, ids, small enums). Everything else, a crate's entry function included, lives in a named submodule and is re-exported.
- A decision function is named after its situation, as a gerund (`removing_slot_content`, `calling_tool`), and lives in the module that owns such decisions, whose name makes it read right (`when::`, `security::`). No wrapper outside that module carries the gerund name, because without its module a gerund reads like a list (`nesting_projects` like "the nested projects"). A query is named after the fact it returns, as a noun phrase (`project_depth`, `deepest_project_after`, `has_instances_below`), and the caller passes that fact to the decision. A function whose work is a side effect, such as file or network I/O, is named after that action, as a verb (`load_templates`). A query that does such I/O takes the verb too (`read_project_depth`).
- **Name each binding after the specific thing it holds.** A local variable, parameter, or field names its value in the domain's terms, so its role reads without its type or initializer: `expired_sessions`, `retry_deadline`, `owner_id`. A value one step removed from a domain term names that step, so the id of an order's owner is `owner_id` and the rows a filter kept are `kept_rows`, never `order` or `rows`. Generic or positional words (`first`, `entry`, `item`, `data`, `result`) qualify a domain noun (`first_content`), and stand alone only in a scope of a few lines whose type says the rest.
- **Name a function after everything its call does.** A call that may create, allocate, or change something says so (`get_or_create`, not `get`), and a wrapper keeps the verb of the call it wraps, so a wrapper around `create_file` is never named `open_file`.
- **Name a function so that its call reads as a phrase.** A query whose argument says of what, where, or to what ends in that preposition: `children_of(node)`, `content_at(parent, slot)`, `distance_to(target)`. A method whose receiver already is that owner needs no preposition (`node.children()`).
- **Argument order.** A function that addresses a place or puts something into it lists from outer to inner, like a path: container, position, content (`content_at(parent, slot)`, `insert_at(parent, index, child)`). A function that moves or converts something takes its subject first and the destination after it (`rename(from, to)`, `reparent(child, new_parent)`). Shared context that many functions pass along, such as a configuration, a state, or a lookup table, comes last. A framework context that a whole family of calls takes, such as the allocator in `animate_with(context, target, …)`, keeps the position that family gives it, because a call that differs from its neighbours reads worse than one that breaks the general rule.
- Imports nest one level at most: a single `{ }` group is fine (`use std::{fs, io};`, `use std::io::{self, Cursor};`), a group inside a group is not (`use std::{fs, io::{self, Cursor}};`). `imports_granularity = "Module"` in `rustfmt.toml` produces this form, checked with `cargo +nightly fmt --check`, because stable rustfmt ignores the option.
- **Stepdown order** governs every ordered list: the items of a module, each type with its `impl` blocks, the methods of an `impl`, and the features in `Cargo.toml`, where a feature comes before the features it enables. Policy constants (limits, thresholds, defaults) and mode or switch enums are the exception and go above the code that selects on them. A constant that holds data, such as a lookup table, a rule set, or a list of embedded files, states no policy and follows the stepdown order. In tests, the test cases come before their helpers.
- Implement or derive `Debug` wherever possible, at minimum on every type reachable from a public API.
- A long closure (roughly more than five statements) containing real logic is extracted into a named function next to its wrapper.
- **Convert with `.into()` where the target type is already known**, such as from a field, a parameter, or an annotated binding (`version: text.into()`, `.map(Into::into)`). Name the type with `T::from(…)` only where inference needs it.

## Correctness (reviewed first)

- **Fail fast, with no defensive programming.** Make illegal states unrepresentable, and reserve `Option` and `Result` for genuine absence and fallible operations. An inconsistent state that a runtime boundary still lets through is a broken invariant. Surface it at the decision point with `assert!` or `assert_eq!` (`debug_assert!` when the check is expensive on a hot path), not by returning `Err`, `None`, or a default that no caller can handle. This covers the states the code itself guarantees. Input from another party follows the next rule.
- **Report another party's mistakes as errors.** Input that another party controls, such as a client crate's declarations, a file, a network peer, or a user, is checked where it enters. A mistake is returned as an error that names the culprit, and the program keeps running when it can.
- **Type before assert.** When independent flags or options have a combination that must never occur, the fix is a type with no case for it (an enum instead of two `bool`s), built in one place that asserts the invariant once. A review that finds such a combination proposes the type first, and a lone assertion only when no type can carry the rule.
- **Seal calls with a token, not only impls.** A sealed trait stops outside impls, but a bound on the public trait still reaches every supertrait method. A method that only the crate may call takes a token type with a private constructor.
- A mirrored cache of mutable state needs a stated justification.
- Errors carry the context needed to locate their cause.

## Crates

- Look up a crate's newest version, features, and repository with `cargo info <crate>`, and its API in the source under `~/.cargo/registry/src/` after `cargo fetch`. Fetch docs.rs or crates.io only for what neither shows, because their pages run to hundreds of thousands of characters.

## Verification

- Verify a change with `cargo clippy`, passing the targets and features you would pass to `cargo check`. Clippy runs the full check, so a separate `cargo check` first only repeats the build.
