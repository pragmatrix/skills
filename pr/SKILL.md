---
name: pr
description: 'Commit all outstanding changes, run formatting and tests, and create or update a GitHub PR or GitLab MR using gh or glab. Use when the user wants to commit work and open or update a PR or MR.'
argument-hint: 'Base branch (default: derived from git and the hosting CLI)'
user-invocable: true
---

# Create PR

Commit all outstanding work, run the formatting and test gates, and open/update a GitHub PR or GitLab MR for the current branch. This path does **not** rebase or run a code review.

## When to Use

Use when the request includes anything like:
- commit and open a PR
- commit this and PR it
- create/update a PR for the current branch
- `/pr`

Do not use when the user wants a rebase or a code review as part of the workflow.

## Prerequisites

- The CLI matching the remote host is installed and authenticated.
- There is a GitHub or GitLab remote for the repo.
- The current branch has unmerged commits it makes sense to review.

## Inputs

- Base branch. By default it is the parent branch when the parent has an open PR, which stacks this PR on the parent's.
  - The parent is the local branch other than the current one that HEAD contains (`git branch --merged HEAD`) with the fewest commits between it and HEAD (`git rev-list --count <branch>..HEAD`).
  - Its open PR shows in `gh pr list --head <branch> --state open`, or in `glab mr list --repo <group/project> --source-branch <branch>` on GitLab.
  - Without such a parent, derive the base from `git`/`gh`, where common defaults are `master` or `main`, then fall back to the branch that HEAD diverged from, or ask if ambiguous.

## Procedure

Invoking this skill is the go-ahead to commit the work already in the tree. Every change made during the run (formatting or test fixes) is shown to the user and committed only once the user says to commit.

1. **Confirm prerequisites.**
   - Inspect `git remote -v` to determine whether the repository is hosted on GitHub or GitLab.
   - Invoke the matching host CLI directly when creating or inspecting the PR. If it is unavailable or authentication fails, report that failure then.
   - Derive the GitLab repository path from the remote and pass it explicitly with `--repo <group/project>` because automatic lookup can fail for self-hosted GitLab remotes.
   - Capture the current branch: `git branch --show-current`.
   - Determine the base branch and the diff range `base...HEAD`.
   - Detect affected submodules: submodules with unmerged commits on a dedicated branch (check `git status` / `git submodule status`); note each one's repo and branch. Skip clean submodules.

2. **Finalize affected submodule PRs first (recursive).**
   - For each affected submodule, recursively run this entire skill inside the submodule on its branch before proceeding with the parent: commit outstanding work, then create or update the submodule's PR. Submodules may themselves contain submodules, so recurse depth-first (submodules of submodules first).
   - **Do not mention the parent project in a submodule's PR body.** A submodule PR describes only the submodule's own changes and must stand alone (no references to the parent repo, its branches, or its feature names). Cross-references flow one way only: the parent's PR references the submodule PRs, never the reverse.
   - Finalize submodules before the parent so the parent's submodule pointer bump references a commit that is already PR'd upstream. Ideally merge the submodule PR before finalizing the parent so the parent's pointer targets a merged commit.
   - After each submodule is finalized, the parent shows an updated pointer; include that pointer bump in the parent's own finalization.

3. **Commit outstanding work.**
   - Load and follow the **commit** skill to split any uncommitted changes in the working tree into logical, scope-prefixed commits. The **commit** skill runs the formatting and test gates before committing, so the committed state is formatted and passes tests.
   - Do not proceed until the working tree is clean (all changes committed).
   - Push the branch, because the commit skill does not push and the PR/MR shows only pushed commits. First run the checks CI runs, which are the repository's `just qa` recipe when it has one, otherwise the lint and format commands from its CI workflow. Commit any fix with the **commit** skill. Then push with `git push`, or with `git push -u origin <branch>` when the branch has no upstream yet.

4. **Create or update the PR/MR.**
   - Draft the proposed title and complete body, including any required submodule references. Present both so the user can read them in one step. Put the title in your message. Write the body out in full, or link its file as a clickable Markdown link (`[name](/absolute/path)`) and never as a bare path. Ask for explicit permission to post or update the remote PR/MR. Do not create or update the PR/MR until the user approves the exact text, or provides revised text.
    - On GitHub, detect with `gh pr view <branch>`, create with `gh pr create --base <base> --head <branch> --title <title> --body-file <file>`, or update with `gh pr edit <pr> --title <title> --body-file <file>`.
    - On GitLab, detect with `glab mr view <branch> --repo <group/project>`, create with `glab mr create --repo <group/project> --source-branch <branch> --target-branch <base> --title <title> --description-file <file> --yes`, or update with `glab mr update <mr> --repo <group/project> --title <title> --description-file <file> --yes`.
   - **When multiple PRs exist (submodule and parent), reference the submodule PRs from the parent's PR body.** Add a `## Submodule PRs` H2 section listing each affected submodule, its branch, and its PR link (e.g. `- mylib@branch: <url>`), placed so reviewers can see the dependent changes. The submodule's own PR body must not mention the parent project in return (see step 2).
   - **Write the title and body with the writing-for-humans skill**: load and follow it for the reader, the voice, the sourcing of reasons, and the AI-assistance disclosure that ends the body.
   - Structure the body with H2 (`##`) headings in this order: `## Why`, `## Summary`, then optional further H2 sections when they improve reviewability (e.g. `## Details`, `## Validation`, `## Submodule PRs`).
   - **`## Why` is the pitch: at most three short sentences**, readable in ten seconds. Name the problem (the concrete need, defect, constraint, or operational problem) and what it costs, and link only where the problem is reported, such as an issue or an upstream PR. The test: a reviewer who reads only `## Why` knows what was wrong.
   - **`## Summary` opens with the link to the ADR that records the decision**, when there is one, since the ADR answers the problem rather than stating it.
   - **A large change gets `## Size`**, right after `## Summary`, when its diff to the base changes more than 1,000 lines, added plus removed (`git diff --numstat <base>...HEAD`). One sentence gives the totals and the file count. A table follows with the lines added and removed per area, such as a crate, an example, docs, or generated code, so reviewers see where the lines come from before they start. Its rows sum to the totals. Recount it whenever later commits change the diff.
   - **Detail goes into `## Details`**, after `## Summary`: the mechanism behind the problem, measurements, history, and alternatives weighed. Write it only when a reviewer needs it to judge the change and no linked ADR or issue already says it.
   Author the body in a temp file and pass it through `--body-file` for `gh` or `--description-file` for `glab` so the body is passed reliably.
   - Confirm the PR was created/updated successfully. This is the skill's end state by default — do **not** merge on your own.

5. **Wrap up.**
   - Report the PR result (number/URL, base → head).
   - Note any residual risks or deferred findings.
   - If the user asks to merge or clean up the branch, that is a separate step done only on their explicit request.

## Decision Points

- If the matching host CLI is not installed or authenticated, or there is no supported GitHub/GitLab remote: stop and tell the user what's needed.
- If the base branch is ambiguous: ask which base to diff against and target.
- If the working tree is dirty: run the **commit** skill to commit outstanding work before creating the PR.
- If submodules are affected: finalize each affected submodule's PR first (recursively) before the parent, so the parent's pointer bump references an already-PR'd commit, and reference the submodule PRs in the parent's PR body.
- If the user wants a rebase or a code review as part of the workflow, note that this skill does not perform those steps.

## Completion Criteria

Mark the skill complete when all of the current request's steps are true:
- Outstanding work was committed with the commit skill (which enforces the formatting and test gates)
- If submodules were affected: each affected submodule's PR was finalized (recursively) before the parent's PR, and the parent's PR body references the submodule PRs
- A PR exists for the branch (created or updated) reflecting the final state
- The PR was merged only on an explicit user request

## Output Template

1. PR
   - Created or updated: host, title, number/URL, base → head
   - If submodules were affected: each submodule PR finalized first (title, number/URL), referenced from the parent's PR body
2. Notes
   - Residual risks, deferred findings, next steps (e.g. awaiting user to merge/auto-merge, or to clean up the branch)
