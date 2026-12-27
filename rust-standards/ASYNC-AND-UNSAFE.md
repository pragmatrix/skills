# Async and Unsafe Rust

The Rust house standards for code that is `async` or contains `unsafe`. They add to [`rust-standards.instructions.md`](rust-standards.instructions.md), which points here.

## Async

- **A blocking guard ends before the next `.await`.** A `std::sync` or `parking_lot` guard is dropped in an inner block before the function awaits, because a guard held across an await readily deadlocks, and the compiler stops it only when the future must be `Send`. Clippy's `await_holding_lock` reports it.
- **New code that locks plain data uses `parking_lot::Mutex`.** It doesn't know poisoning, so no caller has to handle a panic in another thread. Existing code may stay on `std::sync::Mutex`, also when a change touches it. State behind a lock stays valid at each point where the code can panic. `tokio::sync::Mutex` is for a guard that must span an `.await`. A resource that many tasks share is often better owned by one task that the others reach through messages.
- **Every spawned task has an owner.** Its `JoinHandle` is kept, or the task joins a `JoinSet`, so shutdown awaits or aborts it and its panic is observed. Each branch of a looping `tokio::select!` is cancel-safe, because the losing branch's future is dropped mid-operation. Check each method's documented cancel safety.
- **An async method of a public trait is declared as `fn name(&self) -> impl Future<Output = T> + Send`** and implemented with `async fn`, because a bare `async fn` in the trait leaves callers unable to require `Send`. `#[async_trait]` or manual boxing is for a trait that must be used as `dyn Trait`.
- **Blocking work stays off the runtime's worker threads.** Work that blocks or burns CPU, such as file I/O or a synchronous database driver, runs on `spawn_blocking`, its own thread, or rayon.
- **Channels are bounded**, so a slow consumer pushes back on its producers. An unbounded channel states why its size stays bounded in practice.

## Unsafe

- **`unsafe` lives in the smallest module that needs it.** The workspace denies `unsafe_code`, and only that module lifts the lint. Each `unsafe fn` has a `# Safety` doc section, and the module exposes a safe API. Its tests pass under `cargo +nightly miri test`, except those that call foreign functions, most of which Miri can't run. `unsafe` used to silence the borrow checker is a finding.
- **An `unsafe` block gets a comment only if a harmless-looking edit, there or elsewhere, would make it unsound, and neither the compiler nor the code next to it shows that.** The comment says what must stay as it is, and why, such as "C calls this pointer after we return, so the callback must never be freed". If a check, a type, the function's doc, or its `# Safety` section already shows it, or if the call is `unsafe` only because it is a binding, there is no comment. A comment at every block is filler that readers learn to skip.
- **`std::env::set_var` and `remove_var` are `unsafe` from edition 2024 on**, because they are unsound while another thread may read the environment. Call them only before any thread is spawned, or pass the configuration explicitly instead.
