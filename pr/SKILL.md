---
name: pr
description: 'Commit all outstanding changes, run formatting and tests, and create or update a GitHub PR or GitLab MR using gh or glab. Use when the user wants to commit work and open or update a PR or MR.'
argument-hint: 'Base branch (default: derived from git and the hosting CLI)'
user-invocable: true
---

# Create PR

This skill does not rebase or run a code review. When the user wants either, say so.

## Inputs

- Base branch. By default it is the parent branch when the parent has an open PR, which stacks this PR on the parent's.
  - The parent is the local branch other than the current one that HEAD contains (`git branch --merged HEAD`) with the fewest commits between it and HEAD (`git rev-list --count <branch>..HEAD`).
  - Its open PR shows in `gh pr list --head <branch> --state open`, or in `glab mr list --repo <group/project> --source-branch <branch>` on GitLab.
  - Without such a parent, derive the base from `git` and the host CLI, usually `master` or `main`, then fall back to the branch that HEAD diverged from. Ask when the base stays ambiguous.

## Procedure

Every commit of the run, of the work already in the tree and of fixes made during the run (formatting or test fixes), waits for the user's word to commit, as the **commit** skill's gate requires.

1. **Confirm prerequisites.**
   - Read `git remote -v` to tell GitHub from GitLab.
   - Call the matching host CLI directly, without checking it first. When it is missing or not authenticated, or the repository has no GitHub or GitLab remote, stop and tell the user what is needed.
   - On GitLab, pass the repository path derived from the remote as `--repo <group/project>` to every `glab` call, because automatic lookup can fail for self-hosted GitLab remotes.
   - Determine the current branch, the base branch, and the diff range `base...HEAD`.
   - List the affected submodules, those with unmerged commits on a dedicated branch (`git status`, `git submodule status`), with each one's repository and branch.

2. **Finalize affected submodule PRs first, depth-first.**
   - Run this entire skill inside each affected submodule, on its branch, before the parent, and recurse into its own submodules first.
   - A submodule's PR describes only its own changes and stands alone. It never mentions the parent repository, its branches, or its feature names. References run one way, from the parent's PR to the submodule PRs.
   - Ideally the submodule PR is merged before the parent is finalized, so the parent's submodule pointer targets a merged commit.
   - Include each updated submodule pointer in the parent's own commits.

3. **Commit outstanding work.**
   - Follow the **commit** skill to split the uncommitted changes into logical, scope-prefixed commits. It runs the formatting and test gates before committing. Go on only once the working tree is clean.
   - Push the branch, since the commit skill does not push. First run the checks CI runs, which are the repository's `just qa` recipe when it has one, otherwise the lint and format commands from its CI workflow. Commit any fix with the **commit** skill. Then push with `git push`, or with `git push -u origin <branch>` when the branch has no upstream yet.

4. **Create or update the PR/MR.**
   - Draft the title and the complete body, and show both in one message: the title in the text, and the body in full or as a clickable Markdown link to its file (`[name](/absolute/path)`), never as a bare path. **Create or update the PR/MR only after the user approves the exact text or supplies a revision.** Write the body to a temp file for these commands:
     - On GitHub, detect with `gh pr view <branch>`, create with `gh pr create --base <base> --head <branch> --title <title> --body-file <file>`, or update with `gh pr edit <pr> --title <title> --body-file <file>`.
     - On GitLab, detect with `glab mr view <branch> --repo <group/project>`, create with `glab mr create --repo <group/project> --source-branch <branch> --target-branch <base> --title <title> --description-file <file> --yes`, or update with `glab mr update <mr> --repo <group/project> --title <title> --description-file <file> --yes`.
   - The parent's PR body lists each affected submodule's PR in a `## Submodule PRs` section, one line per submodule with its branch and PR link (e.g. `- mylib@branch: <url>`). The submodule's body does not mention the parent (step 2).
   - Load the **writing-for-humans** skill for the title and body, including the AI-assistance disclosure that ends the body.
   - Structure the body with H2 headings in this order: `## Goal`, `## Rationale`, `## Progress` (only for a PR that implements a plan in phases), `## Changes`, then optional H2 sections that help the review, such as `## Size`, `## Details`, `## Validation`, and `## Submodule PRs`.
   - `## Goal` says what the PR delivers in at most three short sentences, so that a reviewer who reads only this section knows it. It links the ADR that records the decision when there is one. A fix states its goal as the problem it removes ("the scroll position no longer jumps when …").
   - `## Rationale` says in a few sentences why that goal is wanted: the need it serves, or the defect and what it costs, not how the change works. It links only where the reason is recorded, such as the ADR, an issue, or an upstream PR.
   - `## Progress` lists the phases of the plan as a checklist, with the phases that are in ticked. Such a PR opens as a draft and stays one until every box is ticked.
   - `## Changes` describes the diff, organized by the goal. While unticked phases remain, it is titled `## Changes so far`.
   - `## Size` follows `## Changes` when the diff to the base changes more than 1,000 lines, added plus removed (`git diff --numstat <base>...HEAD`). One sentence gives the totals and the file count, with "so far" while unticked phases remain. A table follows with the lines added and removed per area, such as a crate, an example, docs, or generated code, and its rows sum to the totals. Recount it whenever later commits change the diff.
   - `## Details` follows `## Changes` and `## Size`. It holds supporting work that serves the goal only indirectly, such as renames, refactors, and cleanups, the mechanism behind a change, measurements, history, and alternatives weighed. Write it only when a reviewer needs it to judge the change and no linked ADR or issue already says it.
   - Confirm that the PR/MR was created or updated. This is the end state: merge or clean up the branch only on the user's explicit request.

5. **Wrap up.**
   - Report the PR/MR with its host, title, number or URL, and base → head, and each submodule PR finalized before it, with its title and number or URL.
   - Then note residual risks, deferred findings, and next steps, such as the user's merge or branch cleanup.
