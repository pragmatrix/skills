# Agent Skills

Agent skills for Claude Code, GitHub Copilot, and other coding agents that read `SKILL.md` folders: workflow orchestration (git, PRs, reviews), an interview technique for stress-testing plans, Rust code review/style, and project scaffolding.

## Skills

**Invoked by** says who starts a skill: _you_ (as a slash command, e.g. `/grill-me`), the _agent_ (when the task matches the skill's description), or _both_. **Agents** says where a skill works: _any_ agent that reads skill folders, or _Claude Code_ only.

| Skill | Invoked by | Agents | Description |
|---|---|---|---|
| [`grill-me`](./grill-me/) | you | any | Entry point for a grilling session about a plan or design. |
| [`grill-fast`](./grill-fast/) | you | any | Settle a plan's decisions fast: one-way doors asked in batched question rounds, two-way doors auto-resolved, all recorded in a decision ledger. |
| [`grill-tree`](./grill-tree/) | you | any | Like `grill-fast`, but a bundled tool keeps the decision tree and ledger in a state file and renders each round, so the same state yields the same questions. |
| [`grill-with-docs`](./grill-with-docs/) | you | any | Grilling session that also builds domain docs (`GLOSSARY.md`, ADRs) as you go. |
| [`grilling`](./grilling/) | both | any | The reusable interview primitive: relentless, frontier-based questioning until every decision is settled. |
| [`domain-modeling`](./domain-modeling/) | both | any | Actively build and sharpen a project's domain model; update glossary and ADRs inline. |
| [`design-for-simplicity`](./design-for-simplicity/) | both | any | Apply Rich Hickey's "Simple Made Easy" to architecture, API design, and reviews. |
| [`writing-for-agents`](./writing-for-agents/) | both | any | How to write skills, `AGENTS.md`, `CLAUDE.md`, and other documents agents consume. |
| [`writing-for-humans`](./writing-for-humans/) | both | any | How text for people reads: PR and MR descriptions, comments, review replies, release notes. |
| [`condense-instructions`](./condense-instructions/) | both | any | Condense a skill, `AGENTS.md`, or house standard for frontier models: established terms replace prose, overlaps merge, no-ops go. |
| [`retro`](./retro/) | you | any | Run a retrospective on a coding session and suggest improvements to the agent's environment. |
| [`learn`](./learn/) | you | any | Update agent memory from what was surprising in the session; merges, generalizes, and prunes entries. |
| [`read-only`](./read-only/) | you | any | Restrict the session to inspection and analysis, no modifications. |
| [`bugfix`](./bugfix/) | both | any | Bug-fixing workflow: root-cause evidence and a focused hypothesis test before production edits. |
| [`diagnosing-bugs`](./diagnosing-bugs/) | both | any | Diagnosis loop for hard bugs and performance regressions. |
| [`commit`](./commit/) | both | any | Split a dirty working tree into logical, scope-prefixed commits with format/test gates. |
| [`pr`](./pr/) | both | any | Commit outstanding work, run gates, and open/update a GitHub PR or GitLab MR. |
| [`finalize-pr`](./finalize-pr/) | both | Claude Code | Full finalize flow: commit, rebase, review, gates, then open/update the PR. |
| [`update-pr`](./update-pr/) | both | any | Post a PR comment summarizing what changed in the current session and what is still open. |
| [`pr-threads`](./pr-threads/) | both | any | List a GitHub PR's review threads with their resolution state, and resolve them. |
| [`preview`](./preview/) | both | any | Preview pending changes (unstaged, staged, unpushed) as type-change and integration diagrams before reading the diff. |
| [`review`](./review/) | both | any | Any-language code review: loads the matching review skill and shared standards, audits comments and tests, severity-ordered findings. |
| [`code-review-core`](./code-review-core/) | agent | any | Language-agnostic review procedure, audits, and output template that language review skills load. |
| [`code-standards`](./code-standards/) | agent | any | Shared house standards for code in any language (design, tests, comments) that the review and language standards skills build on. |
| [`rust-standards`](./rust-standards/) | agent | any | Shared Rust house standards (simplicity, performance, tests, comments, structure, correctness) used by all Rust skills. |
| [`rust-code-review`](./rust-code-review/) | both | any | Severity-ordered Rust code review with file/line evidence. |
| [`rust-code-style`](./rust-code-style/) | both | any | Behavior-preserving Rust style refactors aligned to repository conventions. |
| [`handle-reviews`](./handle-reviews/) | both | Claude Code | Handle review results that reach the session: background review findings, review subagent reports, PR review comments. |
| [`architecture`](./architecture/) | both | any | Keep a Rust workspace's `ARCHITECTURE.md` current: a derived code graph of crates, modules, and external crates, checked against the components declared in `architecture.toml`. |
| [`architecture-review`](./architecture-review/) | both | any | Review a change's effect on the architecture: note every graph change and judge the dependency structure. |
| [`project-setup`](./project-setup/) | both | any | Scaffold a Rust workspace with tooling conventions and the three-layer AI instruction architecture. |
| [`youtube-summary`](./youtube-summary/) | both | any | Download a YouTube transcript and summarize it: notable points, action plan, critique of weak claims. |
| [`pdf2md`](./pdf2md/) | both | any | Keep a Markdown text file next to every PDF in a Git repository, page by page, with OCR for scans and a hash that marks it outdated. |

### Dependencies

Some skills use others by name and expect them to be installed next to them:

- `grill-me` → `grilling`
- `grill-with-docs` → `grilling`, `domain-modeling`
- `retro` → `writing-for-agents`
- `condense-instructions` → `writing-for-agents`
- `pr` → `commit`, `writing-for-humans`
- `finalize-pr` → `commit`, `pr`, `review`, `handle-reviews`, `pr-threads`, `rust-code-style`
- `update-pr` → `pr-threads`, `writing-for-humans`
- `review` → `code-standards`, the review skill for the language (`rust-code-review` + `rust-standards` for Rust)
- `rust-code-review` → `code-review-core`, `rust-standards`
- `rust-code-style` → `rust-standards`
- `rust-standards` → `code-standards`
- `handle-reviews` → `grill-fast`
- `architecture-review` → `architecture`
- `project-setup` → `review`

Some skills also need command-line tools:

- `gh` (GitHub) or `glab` (GitLab): `pr`, `finalize-pr`, `update-pr`, `pr-threads`
- `python3`: `grill-tree`, `youtube-summary`, and (3.11 or newer) `architecture`, `architecture-review`, `pdf2md`
- Poppler (`pdftotext`, `pdfinfo`, `pdftoppm`), optionally Tesseract for scans: `pdf2md`
- `cargo-modules`: `architecture`, `architecture-review`

## Installation

Clone the repository anywhere:

```sh
git clone https://github.com/pragmatrix/skills.git ~/src/agent-skills
```

Then make the skills visible in your agent's user-level skills folder: `~/.claude/skills` for Claude Code, `~/.copilot/skills` for GitHub Copilot. Either link the whole clone, when that folder does not exist yet:

```sh
ln -s ~/src/agent-skills ~/.claude/skills
```

or link only the skills you want, together with the skills they depend on (see [Dependencies](#dependencies)):

```sh
mkdir -p ~/.claude/skills
for skill in grill-me grilling; do
    ln -s ~/src/agent-skills/$skill ~/.claude/skills/$skill
done
```

To update, run `git pull` in the clone.

Reviews audit against [`code-standards/code-standards.instructions.md`](./code-standards/code-standards.instructions.md), and Rust reviews also against [`rust-standards/rust-standards.instructions.md`](./rust-standards/rust-standards.instructions.md). GitHub Copilot users can also link both into `~/.copilot/instructions/` so the same standards apply while writing code, not only during review.

## Credits

See [NOTICE.md](./NOTICE.md). The grilling-family, domain-modeling, diagnosing-bugs, retro, and writing-for-agents skills come from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT). `youtube-summary` ports the transcript download of [lstrzepek/obsidian-yt-transcript](https://github.com/lstrzepek/obsidian-yt-transcript) (MIT). Everything else is original work.

## License

[MIT](./LICENSE)
