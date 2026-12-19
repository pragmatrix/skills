---
name: finalize-pr
description: 'Finalize the current branch as a GitHub PR or GitLab MR: commit outstanding work, rebase onto the target branch, review in the background, run formatting and tests, create or update it using gh or glab, then settle the review with the user and push its fixes. If submodules are affected, finalize them first.'
argument-hint: 'Branch to finalize (default: current branch)'
user-invocable: true
---

# Finalize PR

This skill takes the current branch from committed changes to an opened or updated PR or MR, and stops there. It merges only on an explicit request.

For commit, gates, and PR without the rebase and the review, use the **pr** skill instead.

## Prerequisites

If one of these is missing, stop and tell the user what is needed:

- The host CLI (`gh` or `glab`) is installed and authenticated, and the repository has a GitHub or GitLab remote.
- The current branch has unmerged commits worth reviewing.

## Inputs

- Branch (default: `git branch --show-current`).
- Base branch (default: derived as in the **pr** skill's Inputs, which stack this PR on a parent branch that has an open PR). If the base is ambiguous, ask.
- Review depth: quick or thorough, default quick. When the diff is behavior-critical (state transitions, event ordering, protocol boundaries), ask whether to review thorough, and run thorough only on a yes.

## Procedure

Every commit of the run, of the work already in the tree (step 2) and of changes made during the run (review fixes, formatting fixes, version bumps), waits for the user's word to commit, as the **commit** skill's gate requires.

1. **Establish scope.** Determine the host from `git remote -v`. On GitLab, pass the repository path explicitly with `glab --repo <group/project>`, because automatic detection fails for self-hosted remotes. Determine the base branch and the diff range `base...HEAD`.

1.5 **Finalize affected submodules first.** A submodule is affected when it has unmerged commits on a dedicated branch. Run this whole skill on each affected submodule, depth-first, before the parent. The parent's pointer bump then references a commit that already has a PR upstream, ideally a merged one. Include each pointer bump in the parent's finalization.

2. **Commit outstanding work** with the **commit** skill, until the working tree is clean.

3. **Rebase onto the base branch** with `git pull --rebase origin <base>`, or `git rebase <base>` against an existing local tracking ref. Drop commits that upstream has already absorbed, such as an identical fix merged through another PR, so the diff holds only this branch's work. Re-run the full test suite after the rebase, so the reviewed state is verified.

4. **Start the review in the background.**
   - Review only the commits no earlier review has covered. A saved log under `git rev-parse --git-path reviews` covers the range its `Reviewed: <base sha>..<head sha>` line names. A log whose `Reviewed:` line says `partial`, or that has none, covers no commit. The rebase gave commits new hashes, so match them by patch id, which a rebase keeps unless it resolved a conflict: compare `git log -p <base sha>..<head sha> | git patch-id --stable` for each log's range against the same for `<base>..HEAD`. A commit that holds only fixes for that review's findings, as the session that made it or its message shows, is covered too. When every commit is covered, skip the review, say so in one line, and continue with step 6. When covered commits come first, start the range after the newest of them. When covered and uncovered commits interleave, or coverage is unclear, ask the user what to review.
   - Dispatch a background subagent, on the model and effort the user's instructions set for a review, that loads and follows the **review** skill on the range. Brief it with the range, the base commit, the changed files, the depth, and the test commands other steps of this run execute, so it leaves those alone.
   - Name the range by commit hashes (`<base sha>...<head sha>`) and have the subagent read files at the head commit (`git show <head sha>:<path>`), because the run keeps committing and editing the working tree while the review runs.
   - Exclude missing version updates from the findings, since step 6 owns versioning.
   - Tell the user the review is running, then continue with step 6 at once.

5. **Settle the review when it arrives**, whichever later step the run is in. The run never waits for it, not even at the PR step, and reports a review that is still running as running.
   - Process the findings with steps 3 to 5 of the **handle-reviews** skill, which feed them into `grill-fast`. Its decision tree also holds one one-way door, the path:
     - **Fix**: address the findings. The fixes land as follow-up commits on the open PR, or before posting when the PR is not open yet.
     - **Proceed**: leave the findings unfixed and record them as residual risks.
     - **Hold**: stop the run. When the PR is already open, offer to mark it as a draft (`gh pr ready --undo <pr>`, or `glab mr update <mr> --draft`), and do so only on a yes.
   - On fix, apply the confirmed ledger, report the edits, commit them with the **commit** skill, re-run step 7, and push to the PR branch. The fix commits get no review of their own. When the fixes change what the PR body says, post an updated body with the user's approval as in step 8.
   - If findings are style-only and a refactor is wanted, hand off to **rust-code-style**.

6. **Version changed public contracts.**
   - If `VERSIONING.md` exists at the repository root, it is the source of truth for which projects and interfaces are versioned, which declarations and histories stay synchronized, and when a release-history entry is required.
   - Otherwise, when the project exposes public network interfaces or APIs and the branch changes them, bump the version of every involved project by Semantic Versioning.
   - Every behavioral change bumps the version by at least a patch, in the commit that introduces it. Behavioral changes include new or altered runtime behavior, protocol changes, new configuration, and new warnings or log outcomes that affect operation. Comments, docs, formatting, and refactors without observable change need no bump. Ask the user only when it is unclear whether a change is behavioral.
   - Describe the public-contract change in the PR.

7. **Run the formatting check, then the current project's full test suite.**
   - Run the formatting check CI runs, such as the `justfile`'s fmt recipe, before the tests and before touching the PR. Fall back to `cargo fmt -- --check` only when there is none, because a project can pin a formatter, such as `cargo +nightly fmt`, that plain `cargo fmt` does not reproduce. If the check reports a diff, apply the formatter, confirm the check is clean, and commit the result.
   - Run the full test suite of the project being finalized, plus the repository's other lint steps from its `justfile` if defined, scoped to the changed project and directly affected crates where needed (`cargo test -p <crate>`). Skip foreign projects: independent nested repositories, submodules finalized separately, dependency projects, and unrelated path-dependency workspaces.
   - Proceed to step 8 only when formatting and tests are green. Otherwise fix, commit, and re-run the checks. Record foreign-project test failures as residual risks instead of changing those projects.

8. **Create or update the PR/MR.**
   - Push the branch first. With an upstream, push with `git push --force-with-lease`, because the rebase may have rewritten pushed commits. Otherwise push with `git push -u origin <branch>`.
   - **Draft, approve, post** exactly as the **pr** skill's step 4: its title and body rules, including no mention of the parent in a submodule PR, and the user's approval of the exact text before `gh pr create`/`edit` or `glab mr create`/`update`. Done when the posted text is the approved text.
   - On an existing GitHub PR, report its open review threads, listed with the **pr-threads** skill.
   - Offer the optional next steps, auto-merge once CI passes and branch cleanup, and wait for direction.

9. **Merge (only on explicit request).**
   - GitHub: run `gh pr merge <pr> --auto --merge` after confirming merge commits are allowed with `gh repo view --json mergeCommitAllowed`.
   - GitLab: run `glab mr merge <mr> --repo <group/project> --auto-merge` after confirming the project's merge method through the GitLab API.
   - A direct `gh pr merge <pr>`, without `--auto`, is a separate step, done only on the user's request.

10. **Clean up the branch (only on explicit request, after the merge).**
   - Delete the remote branch with `git push origin --delete <branch>`.
   - Switch to the base branch and sync: `git checkout <base> && git pull origin <base>`.
   - Delete the local branch with `git branch -d <branch>`, and prune with `git fetch --prune origin`.
   - If the worktree of this workspace is named after the branch, remove it after the branch is deleted, so it does not keep the deleted branch checked out: switch to the base branch, then `git worktree remove <branch>` and `git worktree prune`. Add `--force` only when its uncommitted changes are confirmed unwanted.
   - `--force` succeeds even while an editor such as VS Code has the folder open, and leaves that window on a deleted folder. Prefer closing the window first, and otherwise tell the user to close or reopen it.

11. **Wrap up** with the Output Template.

## Completion Criteria

Mark the skill complete when all of the current request's steps are true:
- Outstanding work was committed with the **commit** skill, and affected submodules were finalized first.
- The branch was rebased onto the base branch, without upstream-absorbed commits.
- The commits no earlier review covered were reviewed with the **review** skill, and the user chose a path (fix, proceed, or hold) in the `grill-fast` ledger. Review fixes were committed and pushed.
- Versioning followed `VERSIONING.md`, or the default Semantic Versioning rule, and every behavioral change carries at least a patch bump in its own commit.
- The formatting check and the current project's full test suite passed before the PR was created or updated.
- A PR exists for the branch, reflecting the final state, and its body opens with `## Goal` and `## Rationale` per the **pr** skill's step 4.
- Auto-merge, a merge, and branch cleanup happened only when requested, and cleanup also removed any worktree named after the branch.

## Output Template

1. PR
   - Created or updated: host, title, number/URL, base → head
   - If submodules were affected: each submodule PR finalized first (title, number/URL)
2. Review Result
   - Findings ordered by severity ([Critical]/[High]/[Medium]/[Low]) or "no findings", or "still running"
   - Which path the user chose: fix / proceed / hold, and the fix commits pushed to the PR
3. Notes
   - Residual risks, deferred findings, next steps (e.g. awaiting user to merge/auto-merge, or to clean up the branch)
