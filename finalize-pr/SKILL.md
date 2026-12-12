---
name: finalize-pr
description: 'Finalize the current branch as a GitHub PR or GitLab MR: commit outstanding work, rebase onto the target branch, review in the background, run formatting and tests, create or update it using gh or glab, then settle the review with the user and push its fixes. If submodules are affected, finalize them first.'
argument-hint: 'Branch to finalize (default: current branch)'
user-invocable: true
---

# Finalize PR

Use this skill to take the current branch from "changes committed" to "PR/MR opened or updated": it commits any outstanding work with the **commit** skill, rebases onto the target branch, starts a code review in the background, runs the formatting check and full test suite, opens or updates a GitHub PR with `gh` or a GitLab MR with `glab`, then settles the review findings with you and pushes any review fixes to the open PR/MR. If submodules are affected, it finalizes them first (recursively) before the parent. Stopping at the PR/MR is the intended end state unless the user explicitly asks to go further. It does **not** merge on its own.

Load and follow the **review** skill for the review portion (step 4) — it dispatches to the matching per-language review skill (e.g. `rust-code-review` for Rust) and the shared standards.

For the path that commits outstanding work, runs the format/test gates, and opens/updates a PR — without the rebase and code review — delegate to the **pr** skill instead.

## When To Use

Use when the request includes anything like:
- finalize this branch as a PR
- finalize this work on GitHub
- review the current branch and open/update a PR for it
- review then PR this work
- prepare this branch for review/merge

The review runs in the background and the run continues past it to the PR. The PR is posted once the user approves its text, and the review findings are settled with the user whenever the review arrives, before or after the PR is open.

## Prerequisites

- The CLI matching the remote host is installed and authenticated.
- There is a GitHub or GitLab remote for the repo.
- The current branch has unmerged commits it makes sense to review.

## Inputs

- Branch (default: current branch via `git branch --show-current`).
- Base branch (default: derive from `git`/`gh`; common defaults are `master` or `main` — fall back to the branch that HEAD diverged from, or ask if ambiguous).
- Review depth: quick or thorough. Default quick. When the diff is behavior-critical (state transitions, event ordering, protocol boundaries), ask the user whether to review it thorough instead, and run thorough only on their yes.

## Procedure

Invoking this skill is the go-ahead to commit the work already in the tree (step 2). Every change made during the run (review fixes, formatting fixes, version bumps) is shown to the user and committed only once the user says to commit.

1. **Establish scope.**
   - Inspect `git remote -v` to determine whether the repository is hosted on GitHub or GitLab.
   - Invoke the matching host CLI directly when creating or inspecting the PR. If it is unavailable or authentication fails, report that failure then.
   - Derive the GitLab repository path from the remote and pass it explicitly with `glab --repo <group/project>` because automatic repository detection can fail for self-hosted GitLab remotes.
   - Capture the current branch: `git branch --show-current`.
   - Determine the base branch and the diff range `base...HEAD`.

1.5 **Finalize affected submodules first (recursive).**
   - Detect affected submodules: submodules with unmerged commits on a dedicated branch (dirty submodules per `git status` / `git submodule status`). Skip clean submodules.
   - For each affected submodule, recursively run this entire skill on the submodule's branch before proceeding with the parent: commit, rebase, review, interact, format/test, and open/update the submodule's PR. Submodules may themselves contain submodules, so recurse depth-first (submodules of submodules first).
   - Finalize submodules before the parent so the parent's submodule pointer bump references a commit that is already PR'd upstream. Ideally merge the submodule PR before finalizing the parent so the parent's pointer targets a merged commit.
   - After each submodule is finalized, the parent shows an updated pointer; include that pointer bump in the parent's own finalization.

2. **Commit outstanding work.**
   - Load and follow the **commit** skill to split any uncommitted changes in the working tree into logical, scope-prefixed commits.
   - Do not proceed until the working tree is clean (all changes committed).
3. **Rebase onto the target branch first.**
   - Rebase the current branch onto the target (base) branch so it is up to date: `git pull --rebase origin <base>` (or `git rebase <base>` against an existing local tracking ref).
   - Drop any commits upstream has already absorbed (e.g. an identical fix merged via another PR), so the diff only contains the work unique to this branch and merge will be conflict-free.
   - Resolve any conflicts that arise during the rebase, commit the resolutions to finalize each replayed commit (`git rebase --continue`), and finish the rebase.
   - Re-run the full test suite after the rebase so the reviewed and later PR'd state is verified (not just the pre-rebase commits).

4. **Start the review in the background.**
   - Review only the commits no earlier review has covered. A saved log under `git rev-parse --git-path reviews` covers the commits of the range its `Reviewed: <base sha>..<head sha>` line names. A log whose `Reviewed:` line says `partial`, or that has none, covers no commit. The rebase in step 3 gives commits new hashes, so match the branch's commits to reviewed ones by patch id, which a rebase keeps unless it resolved a conflict: compare `git log -p <base sha>..<head sha> | git patch-id --stable` for each log's range against the same for `<base>..HEAD`. A commit is also covered when it holds only fixes for that review's findings, as the session that made it or its message shows. When every commit is covered, skip the review, say so in one line, and continue with step 6. When covered commits come first, start the range after the newest of them. When covered and uncovered commits interleave, or coverage is unclear, ask the user what to review.
   - Dispatch a background subagent that loads and follows the **review** skill, applied to the diff `git diff <base>...HEAD`. The review skill selects the matching per-language review skill (e.g. **rust-code-review** for Rust; detect via `git diff --name-only <base>...HEAD` for `.rs` files, treating `Cargo.toml`, `Cargo.lock`, and Rust build scripts as signals) and the shared standards for the languages involved.
   - Put the diff range, the base commit, the list of changed files, and the chosen depth in its brief, so it spends its time on the diff instead of on finding it. The brief also tells it which test commands other steps of this run are executing, so it leaves them alone.
   - Name the range by commit hashes (`<base sha>...<head sha>`), never by `HEAD`, and tell the subagent to read files at the head commit (`git show <head sha>:<path>`). The run keeps committing and editing the working tree while the review runs, so `HEAD` and the files on disk move away from the reviewed state.
   - Tell the user the review is running, then continue with step 6 at once. The review's findings are settled in step 5 whenever they arrive.
   - Do not report missing version updates as review findings. Versioning is evaluated only in step 6.

5. **Settle the review when it arrives.**
   - Settle the findings as soon as the review's notification arrives, whichever later step the run is in. Until then, the run continues. Report a review that is still running as running, and never predict its findings.
   - Process the findings with steps 3 to 5 of the **handle-reviews** skill, which feed them straight into `grill-fast`. Its decision tree also holds one one-way door, the path:
     - **Fix** — you address findings. The fixes land as follow-up commits on the open PR, or before posting when the PR is not open yet.
     - **Proceed** — leave the findings unfixed and record them as residual risks in the wrap-up.
     - **Hold** — stop the run. When the PR is already open, offer to mark it as a draft (`gh pr ready --undo <pr>`, or `glab mr update <mr> --draft` on GitLab) and do so only on a yes.
   - If the user chooses to fix, apply the confirmed ledger, report the edits, and ask to commit. Run the **commit** skill once the user says to commit, re-run step 7 on the result, and push the commits to the PR branch. When the fixes change what the PR body says, draft the updated body and post it with the user's approval as in step 8.
   - If findings are style-only and a refactor is wanted, hand off to **rust-code-style** (referenced by the **review** skill for Rust style work).

6. **Version changed public contracts.**
   - Look for `VERSIONING.md` at the repository root. If it exists, follow it as the source of truth for which projects and public interfaces are versioned, which version declarations and histories must stay synchronized, and when a release-history entry is required.
   - If `VERSIONING.md` does not exist, use the default rule: when the project exposes public network interfaces or APIs and the branch changes either, update the version of every project involved in the change according to Semantic Versioning before final checks.
   - **Every behavioral change bumps the version by at least a patch increment**, in the commit that introduces the change. Behavioral changes include new or altered runtime behavior, protocol changes, new configuration, and new warnings or log outcomes that affect operation. Non-behavioral changes (comment updates, doc rewording, formatting, refactors without observable behavior change) do not require a bump.
   - Include the version update in the relevant logical commit and describe the public-contract change in the PR.

7. **Run formatting and lint checks, then the current project's full test suite.**
   - Run the repo's formatting check **before** the test run and before touching the PR, so CI's formatting job does not fail after the PR is opened/updated. Use the check CI runs, such as the `justfile`'s fmt recipe, and fall back to `cargo fmt -- --check` only when there is none. A project can pin a formatter, such as `cargo +nightly fmt`, whose result plain `cargo fmt` does not reproduce.
   - If the check reports a diff, run the matching formatter to apply it, then confirm the check is clean. Treat a clean check as a required gate — format changes must be committed with the **commit** skill before proceeding.
   - Then run the full test suite for the project currently being finalized, plus the repo's other lint steps via its `justfile` if defined. Scope nested commands to the changed project and directly affected crates where needed (e.g. `cargo test -p <crate>`). Do not run test suites for foreign projects: independent nested repositories, submodules being finalized separately, dependency projects, or unrelated path-dependency workspaces merely because they are available from the repository. The PR must reflect a state that builds and passes the current project's tests.
   - Only proceed to the PR step if formatting and the current project's tests are green; otherwise fix, re-run the **commit** skill, and re-run the checks. Record foreign-project test failures as residual risks instead of changing unrelated projects.

8. **Create or update the PR/MR.**
   - Push the branch first, because the commit skill does not push and the PR/MR shows only pushed commits. When the branch has an upstream, push with `git push --force-with-lease`, because the rebase in step 3 may have rewritten commits that were already pushed. Otherwise push with `git push -u origin <branch>`.
   - **Draft, approve, post** exactly as the **pr** skill's step 4: its title and body rules (including no mention of the parent in a submodule PR) and the user's approval of the exact text before `gh pr create`/`edit` or `glab mr create`/`update`. Done when the posted text is the approved text.
   - Confirm the PR was created/updated successfully; do **not** merge on your own.
   - On an existing GitHub PR, report its open review threads, listed with the **pr-threads** skill.
   - Present the optional next steps and wait for direction: enable host-specific auto-merge so the PR/MR merges once CI passes, and/or clean up the branch.

9. **Merge (optional, only on explicit request).**
   - GitHub: run `gh pr merge <pr> --auto --merge` after confirming merge commits are allowed with `gh repo view --json mergeCommitAllowed`.
   - GitLab: run `glab mr merge <mr> --repo <group/project> --auto-merge` after confirming the project merge method through the GitLab API.
   - A direct `gh pr merge <pr>` (without `--auto`) is a separate explicit step, done only on the user's request.

10. **Clean up the branch (optional, only on explicit request).**
   - Delete the remote branch with `git push origin --delete <branch>` (safe once the PR/MR is merged).
   - Switch to the base branch and sync: `git checkout <base> && git pull origin <base>`.
   - Delete the local branch: `git branch -d <branch>` (only after it is merged).
   - Prune stale remote-tracking refs: `git fetch --prune origin`.
   - **Also clean up any git worktree named after the branch you finalize.** If the worktree currently checked out in this workspace matches the branch's name, remove it so it does not linger after the merge: switch back to the base branch, then `git worktree remove <branch>` (optionally with `--force` if it has uncommitted changes, after confirming they are not wanted), and `git worktree prune`. Do this only after the PR is merged and the branch is deleted/synced, so the stale worktree does not keep the deleted branch checked out.
   - `--force` removes the worktree even when another process has its folder open. Git does not check for (and is not blocked by) other processes holding the folder, so this succeeds while VS Code is running there. But doing so leaves that VS Code window pointed at a deleted folder (buffers orphaned, workspace marked removed). Prefer closing the relevant VS Code window before removal, and if you remove while it is open, tell the user that window should be closed/reopened afterward.

11. **Wrap up.**
    - Report the PR result (number/URL, base → head).
    - Note any residual risks or deferred findings from the review step.

## Decision Points

- If the matching host CLI is not installed or authenticated, or there is no supported GitHub/GitLab remote: stop and tell the user what's needed.
- If the base branch is ambiguous: ask which base to diff against and target.
- If the working tree is dirty: run the **commit** skill to commit outstanding work before reviewing.
- If submodules are affected: finalize each affected submodule's PR first (recursively) before the parent, so the parent's pointer bump references an already-PR'd commit.
- If the diff is behavior-critical: ask whether to review thorough. Without a yes, the review stays quick.
- If the diff contains a behavioral change without a version bump: apply the patch (or larger) bump per step 6 before the PR, and ask the user only when it is unclear whether the change is behavioral.
- If the review is still running when the PR text is ready: draft and post the PR anyway, and settle the review when it arrives (step 5).
- If the user picks "fix": commit the fixes with the **commit** skill, re-run the formatting check and tests, and push them to the PR branch. The fix commits get no review of their own.
- If findings are style-only and a refactor is wanted: hand off to **rust-code-style** (via the **review** skill's style-refactor path when applicable).
- If the full test run or formatting check fails: fix, commit via the **commit** skill, and re-run the checks before creating/updating the PR.
- If the user picks "hold": stop the run. Nothing more is created or updated, and an open PR becomes a draft only on the user's yes.

## Completion Criteria

Mark the skill complete when all of the current request's steps are true:
- Outstanding work was committed with the commit skill
- If submodules were affected: each affected submodule's PR was finalized (recursively) before the parent's PR
- The branch was rebased onto the target branch and dropped any upstream-absorbed commits
- The branch was reviewed with the **review** skill (which applies the matching per-language review skill, e.g. rust-code-review for Rust), except for commits an earlier review covered (step 4)
- Findings were settled through `grill-fast`, and the user chose a path (fix, proceed, or hold) in its ledger
- Any review fixes were committed with the commit skill and pushed to the PR branch
- Repository-specific `VERSIONING.md` guidance was followed when present; otherwise the default Semantic Versioning rule was applied
- Every behavioral change in the branch bumped the version by at least a patch increment, committed with the change
- The formatting check CI runs (e.g. the `justfile`'s fmt recipe or `cargo fmt -- --check`) passed cleanly before creating/updating the PR
- The current project's full test suite passed before creating/updating the PR; foreign-project suites were excluded
- The PR/MR body opens with a `## Why` pitch per the **pr** skill's step 4 and links relevant context when available
- A PR exists for the branch (created or updated) reflecting the final state
- If auto-merge was requested: auto-merge was enabled for the PR
- If branch cleanup was requested: the branch was deleted on GitHub, the base branch was checked out and pulled, the local branch was deleted, and any worktree named after the branch was removed
- The PR was merged only on an explicit user request (auto-merge or a direct merge step)

## Output Template

1. PR
   - Created or updated: host, title, number/URL, base → head
   - If submodules were affected: each submodule PR finalized first (title, number/URL)
2. Review Result
   - Findings ordered by severity ([Critical]/[High]/[Medium]/[Low]) or "no findings", or "still running"
   - Which path the user chose: fix / proceed / hold, and the fix commits pushed to the PR
3. Notes
   - Residual risks, deferred findings, next steps (e.g. awaiting user to merge/auto-merge, or to clean up the branch)
