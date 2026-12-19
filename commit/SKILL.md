---
name: commit
description: 'Split a dirty working tree into separated logical commits, each with a mandatory single-line `prefix: summary` message (no body, no attribution). Use when the user explicitly asks for logical/scoped commits, e.g. invoking /commit or requesting commits split by feature. Not triggered by a plain "commit".'
user-invocable: true
---

# Logical Commits

Create clear, reviewable history from a dirty working tree by splitting changes into separate logical commits and committing them one by one.

## When to Use
- User explicitly invokes the skill (e.g. `/commit`) or asks for logical/scoped commits
- Working tree has mixed/staged and unstaged changes that belong to different features
- User wants clean, logically separated history instead of one blob commit

## Procedure

1. **Select one repository (gate).** A run commits in exactly one repository: the most nested one with changes. List every dirty repository — the root when `git status --porcelain` is non-empty, plus each dirty submodule:

   ```sh
   git submodule foreach --recursive --quiet 'test -z "$(git status --porcelain)" || echo "$displaypath"'
   ```

   A parent whose submodule has changes or a moved pointer counts as dirty too, so the candidates are the dirty repositories with no dirty repository beneath them. One candidate: select it. Several candidates (siblings in different subtrees): ask the user which one to commit. No dirty repository: report that and stop. Every later step runs inside the selected repository only; every other repository stays untouched, including the parent's pointer to the selected submodule.

2. **Format the tree.** Run the formatter CI checks against, such as the `justfile`'s fmt recipe, in the selected repository before staging anything, so the committed diff is clean and consistent. Fall back to `cargo fmt` (or the project's equivalent formatter) only when there is none. A project can pin a formatter, such as `cargo +nightly fmt`, whose result plain `cargo fmt` does not reproduce. Do not stage or commit until formatting is applied.

3. **Run the narrowest relevant check.** Documentation-only commits need no tests. For code, run the nearest targeted test filter when one exists; otherwise run the changed package's compile check. Do not run full package, dependent-package, workspace, foreign-project, or benchmark suites by default. Do not run benchmarks or `cargo bench` unless explicitly requested; `cargo check --benches` is allowed only to compile changed benchmark code. A commit that only moves submodule pointers needs no check.

4. **Verify branch state (gate).** Check that the selected repository is on a dedicated working branch before committing anything. A dedicated branch means `git branch --show-current` returns a non-empty branch name (i.e. not detached HEAD) and that branch isn't a shared/mainline branch like `main`, `master`, or `develop`. If the repository is in detached HEAD, on an empty/unborn branch, or on a mainline branch, stop and do not commit — ask the user to check out a dedicated branch first. Running `git status --short` won't reveal this, so verify branch state explicitly.

   When the selected repository has submodules and sets `submodule.recurse=true`, `reset`, `checkout` and `cherry-pick` also move the submodule checkouts: run them as `git -c submodule.recurse=false ...`, then confirm each submodule is still on its branch.

5. **Inspect the tree.** Run `git status --short` to enumerate all staged and unstaged changes, and `git diff --stat` (+ `git diff --staged --stat` if anything is staged) to gauge scope. Note newly untracked files (`??`) too.

6. **Screen for suspicious, unrelated changes (gate).** Before grouping anything into commits, look for changes that should **not** be committed at all: build/test artifacts (e.g. generated images, logs, output files), temporary scaffolding or placeholder code (e.g. `_doc`-suffixed duplicates, WIP stubs), debug leftovers, generated files that are not meant to be tracked, or changes unrelated to the intended work. Inspect the actual diff of anything that looks off rather than trusting file names alone. For each suspicious change, ask the user whether to exclude it (leave it uncommitted) or clean it up (delete/revert it) before proceeding — do not silently commit it, and do not silently drop it either. Only proceed to grouping once the user has decided.

   Two screening traps observed in practice:
   - **Untracked directories that contain nested git repos** (`dir/.git` file pointing elsewhere, no gitlink in the index) show up as one `??` path; `git add .` pulls in their entire vendored contents (thousands of files). Never bulk-add them; check `git ls-tree HEAD <path>` (already tracked?), whether the tree duplicates already-tracked paths elsewhere, and diff the copies before committing anything.

7. **Group into logical parts.** Partition the changes into coherent units — each unit is a single feature, fix, or concern. Files that belong together (implementing one behavior, or a change plus its tests) go in the same commit. Do not commit two unrelated concerns together. Fixes made in this session for review findings, such as those applied with the `handle-reviews` skill or in `finalize-pr`'s review step, form parts of their own, apart from any other work.

8. **Get the user's word to commit (gate).** Commit only once the user has said to commit, in their own message: a `/commit` they typed, or a request that says "commit". A skill that loads this one, such as `pr` or `finalize-pr`, and a request such as "prepare a PR" give no such word, even when the user invoked them. Without it, show the planned commits, each with its message and files, and wait until the user says to commit.

9. **Commit each part, one at a time.** Before the first part, clear the index with `git restore --staged .`, so changes staged before this run join the grouping like any other change and none rides along in a commit unplanned. For each logical part:
   - Stage only the files in that part: `git add <paths>`, then confirm `git diff --cached --stat` lists only them.
   - If a file contains changes belonging to multiple parts, stage only its relevant hunks with **partial staging** so each commit stays coherent. Note that a file cannot be split across commits while its hunks remain unstaged elsewhere — split by hunk, keeping the whole file's hunks accounted for across the commit sequence. Use `git add -p <path>` for this, but prefer the bundled picker `hunk-pick.sh` (next to this file) when naming the hunks up front beats answering prompts, or when the sources use CRLF — it reads and writes bytes, so the patch keeps the file's line endings, which a text-mode patch does not:
   - `<skill-dir>/hunk-pick.sh --list <path>` — number the hunks
   - `<skill-dir>/hunk-pick.sh <path> 1 3 > "$TMPDIR/pick.patch"` — keep hunks 1 and 3
   - `<skill-dir>/hunk-pick.sh a.rs:1,3 b.rs:2 > "$TMPDIR/pick.patch"` — several files in one call; use it instead of a shell loop
     - `git apply --cached --check "$TMPDIR/pick.patch" && git apply --cached "$TMPDIR/pick.patch"`
   - Re-run `--list` after every commit: committing moves the hunks that follow, so earlier numbers no longer describe the diff.
   - After staging a split file, read `git diff --cached` once to confirm only the intended hunks are in it — a hunk boundary can carry an unrelated line (a stray blank line, a reformat) into the commit.
   - When one hunk holds changes of two parts, no hunk picker can split it. Save a copy of the file to `$TMPDIR`. Edit the file in the working tree down to the first part's state, stage and commit it, then restore the saved copy for the next part.
   - Write a **single-line** message summarizing the change in imperative mood — a subject only, never a body. Keep the subject under ~100 characters; do not pad it with long technical explanations.
   - Always prefix the message with the scope: `prefix: summary`, where `prefix` is in kebab-case (e.g. `mt: ...`, `parser: ...`, `cli-shell: ...`) and names the subproject or area the change is scoped to.
   - Never add a trailer, attribution line, or AI-assistance disclosure such as `Assisted-by`, `AI-Assisted`, or `Co-authored-by` — the message is exactly the one-line subject.
   - Commit: `git commit -m "<prefix>: <summary>"` — a single `-m` carrying only the subject.
   - Move to the next logical part.

10. **Push only on request (gate).** Push only when the request that started this run asks for it, such as "/commit and push". A plain `/commit` ends at step 11, which names the unpushed commits. When pushing, first run the checks CI runs: the repository's `just qa` recipe when it has one, otherwise the lint and format commands from its CI workflow. Fix any failure before pushing. If the current branch is a dedicated working branch (verified in step 4) and it has an upstream configured, push the commits to that upstream: `git push`. If the branch is dedicated but has no upstream yet, set one and push: `git push -u origin <branch>`. If the branch is a mainline/shared branch or detached HEAD, do not push. Only push after all commits for the branch are made, so the pushed history is complete.

11. **Finish.** Run `git status --short` to confirm nothing is left in the selected repository, and summarize the commits created (scopes and messages) to the user, saying which of them are not pushed yet. Name any other repository that is still dirty — such as the parent now showing the moved pointer — so the user can run the skill again for it.

