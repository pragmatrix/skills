# Systems Design Lenses

Cross-language heuristics that keep simplicity, readability, and performance aligned. Consult alongside `simple-made-easy-principles.md` for architecture, hot-path design, refactoring, and review.

## Deep Modules Over Temporal Decomposition (Ousterhout)

- Build **deep modules**: a narrow interface hiding substantial machinery. Reject shallow wrappers whose interface mirrors their internals.
- Organize by **information hiding**, not **temporal decomposition**. Splitting a pipeline strictly by execution order leaks the same format or rule across stages (information leakage).
- **Define special cases out of existence**: prefer a rule or predicate that needs no ordering, flag, or exception path over adding machinery to handle one.

## Parse, Don't Validate (King)

- Transform raw wire or boundary inputs **once** into stricter domain types that carry the proof forward.
- Repeated partial checks over raw input throw evidence away, drop exhaustiveness guarantees, and breed parallel side-tables.

## Push Ifs Up, Fors Down (Kladov)

- **Push ifs up**: move branch selection (`Option`, mode flags, preconditions, cheap guards) to the caller so callees become straight-line code over guaranteed inputs.
- **Push fors down**: run tight loops over contiguous batches rather than wrapping branch-heavy per-item calls inside outer loops.

## Data Dominates & Data-Oriented Design (Pike, Acton, Kelley)

- Choose the data structure so the algorithm becomes self-evident (**data dominates**).
- Design for streams and batches ("where there is one, there are many"). Keep related fields inline on contiguous records rather than joining parallel lookup maps across phases.
- Skip fancy structures (hash sets, sorting) when $n$ is small or a single-pass predicate suffices.

## Steady-State Zero Allocation & Explicit Invariants (TigerStyle)

- Treat per-tick or inner-loop dynamic allocation as a design smell. Stream via iterators/callbacks or reuse scratch buffers in steady state.
- Separate the **control plane** (decisions, validation, batching) from the **data plane** (predictable, allocation-free loops).
- Assert both positive and negative space with split, single-condition assertions. Order names from most to least significant, units/qualifiers last (`latency_ms_max`, `frame_time_prev`).

## Locality of Behavior & Semantic Compression (Gross, Carmack, Muratori)

- Keep stateful orchestration **local and flat**: make state transitions visible in one sequence rather than scattering mutations across tiny helpers or out-parameters.
- Extract **pure functions** freely; compress genuinely repeated domain rules (**semantic compression**). Avoid premature polymorphism or micro-functions that hide control flow and hurt cache locality.

## Functional Core, Imperative Shell (Bernhardt)

- Isolate pure calculations, predicates, and data transforms from the thin imperative shell that owns mutable state and I/O, so core rules are readable and testable without a full runtime harness.
