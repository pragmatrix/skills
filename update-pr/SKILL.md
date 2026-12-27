---
name: update-pr
description: 'Post a comment on the GitHub or GitLab PR for the current branch with a concise summary of what changed in the current session (not the whole branch), plus what is still open. Never @mentions or addresses other participants. Use when the user wants to post an update on the PR about the work done in this session, e.g. invoking /update-pr or "update the PR with what we did".'
argument-hint: 'Optional: extra notes to include in the comment'
user-invocable: true
---

# Update PR

Post a comment on the PR for the current branch reflecting **what we did in this session** — not the whole branch. It does **not** commit, rebase, or review code, and it never edits the PR description.

## When to Use

Use when the request includes anything like:
- update the PR with what we did this session
- post an update on the PR
- `/update-pr`

## Prerequisites

- `gh` (GitHub) or `glab` (GitLab) CLI is installed and authenticated.
- There's a remote for the repo.
- The current branch has an open PR.

## Procedure

1. **Check the basics.**
   - Pick the CLI: `gh` for GitHub, `glab` for GitLab. Invoke it directly when inspecting or posting to the PR; report an availability or authentication failure only if that operation fails.
   - Get the current branch: `git branch --show-current`.
   - Find the branch's open PR in `origin`'s repo and, when `git remote -v` lists an `upstream` remote, in that one too, because a PR opened from a fork lives there. Search each with `gh pr list --repo <owner/name> --head <branch> --state open --json number,url,headRefOid,headRepositoryOwner`, or on GitLab with `glab mr list --repo <owner/name> --source-branch <branch> --output json`, which lists only open ones.
   - Take the PR whose head repository (on GitLab, its source project) is the one the branch is pushed to. The branch name alone also matches other contributors' PRs. Use the repo where the PR was found for every later `gh`/`glab` call. If neither repo has such a PR, stop and tell the user — don't create one (use the `pr` skill for that).

2. **Recall what we did this session.**
   - Summarize from memory what changed in this session — the areas worked on and the outcome, at the level of detail the PR's readers care about (see step 4). Don't query the session store; use what you remember from the conversation.
   - Keep it short: a few bullet points.
   - Fold in any optional user notes.
   - Open review threads are still-open items; on GitHub, list them with the **pr-threads** skill.
   - A session's outcome is committed changes, verification results the PR's readers can check (an audit run, a test or benchmark result, a confirmation that the branch fixes or is unaffected by an issue), or both. If the session has neither, stop and don't post — tell the user there's nothing to report.

3. **Check for uncommitted changes and unpushed commits (gate).**
   - Run `git status --short`, and list the commits the PR lacks with `git log --oneline <PR's head commit>..HEAD`. If either shows anything, ask the user whether it's OK to proceed before drafting anything. If the user declines, stop.
   - If they agree, exclude both from the summary, because the PR's readers can't see them. If nothing else is left to report, stop as in step 2.

4. **Draft the comment.**
   - **Never trigger interactions with other participants.** No @mentions, and no questions addressed to reviewers or anyone else — state open items plainly. The only exception is something genuinely blocked that the user cannot resolve alone, and even then phrase it as a neutral remark, without an @mention and without asking anyone to act.
   - **Write the comment with the writing-for-humans skill**: load and follow it for the reader, the language, the voice, and the AI-assistance disclosure that ends the comment.
   - Summarize the session's outcome rather than its commits. The PR's history already lists every commit.
   - Two sections, then the disclosure:
     ```markdown
     **What's changed**

     <concise session summary>

     **What's open**

     <unfinished / deferred / in-progress items, stated plainly; or omit this section if none>

     <the disclosure from writing-for-humans>
     ```
   - **If this skill was already used earlier in the session**, don't draft a full duplicate — check the PR comment thread for a prior update comment and draft only the *updates* since then, so the thread stays concise.

5. **Review the comment (gate).**
   - Show the user the full comment text and ask for approval before posting. Do not post until they approve; if they request changes, revise and re-show until approved. If the user declines to post, stop.

6. **Post the comment.**
   - Post the content as a new comment on the PR. Use `gh pr comment <pr> --body-file <file>` (or `glab mr note create <mr> --message "$(cat <file>)"`, since `--message` takes the text, not a file), adding `--repo <owner/name>` when the PR lives in the upstream repo, and building the body in a temp file.
   - Confirm the comment was posted and report the URL the command prints.

7. **Wrap up.**
   - Report the PR number/URL and a one-line recap of the comment you wrote, in the form:
     - PR: commented on title, number/URL
     - Summary: one-line recap of the comment written
