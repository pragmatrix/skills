# NOTICE

This repository contains agent skills, some of which come from or build on third-party sources. This file keeps the license notices of those sources, and its status table shows how closely each such skill follows its upstream.

## Upstream status

Each skill below comes from an upstream source. **Relation** says how much: a _copy_ is identical to the upstream files, a _modified_ copy adds local changes on top of them, a _port_ translates upstream code, and _inspired_ means original text built on upstream ideas. **Synced to** is the upstream release the skill matches, and **Checked** is the date the upstream was last compared with it. Every skill not listed is original work.

| Skill | Upstream | Relation | Synced to | Checked |
|---|---|---|---|---|
| `diagnosing-bugs` | mattpocock/skills | copy | `v1.3.2` | 2026-12-19 |
| `retro` | mattpocock/skills | copy | `v1.3.2` | 2026-12-19 |
| `writing-for-agents` | mattpocock/skills | modified (`SKILL.md`) | `v1.3.2` | 2026-12-19 |
| `domain-modeling` | mattpocock/skills | modified (`SKILL.md`, `ADR-FORMAT.md`, added `ROADMAP-FORMAT.md`) | `v1.3.2` | 2026-12-19 |
| `grill-fast` | mattpocock/skills | inspired | — | — |
| `youtube-summary` | lstrzepek/obsidian-yt-transcript | port (`transcript.py`) | `1.5.0` | 2026-12-19 |
| `design-for-simplicity` | Rich Hickey, "Simple Made Easy" | inspired | — | — |
| `code-review-core` | lukehutch/skills | inspired | `ac131e9` | 2026-12-19 |
| `review` | lukehutch/skills | inspired | `ac131e9` | 2026-12-19 |
| `handle-reviews` | lukehutch/skills | inspired | `ac131e9` | 2026-12-19 |
| `rust-standards` | lukehutch/skills | inspired | `ac131e9` | 2026-12-19 |
| `code-standards` | lukehutch/skills | inspired | `ac131e9` | 2026-12-19 |
| `project-setup` | lukehutch/skills | inspired | `ac131e9` | 2026-12-19 |

## Matt Pocock — mattpocock/skills

The following skills come from
[mattpocock/skills](https://github.com/mattpocock/skills), release `v1.3.2`. Some are
modified from the originals, and the others are unchanged copies:

- `domain-modeling` — from `skills/engineering/domain-modeling`, including `ADR-FORMAT.md` and `GLOSSARY-FORMAT.md`
- `diagnosing-bugs` — from `skills/engineering/diagnosing-bugs`, including `scripts/hitl-loop.template.sh`
- `retro` — from `skills/engineering/retro`
- `writing-for-agents` — from `skills/productivity/writing-for-agents`, including `SKILL-MECHANICS.md`

`grill-fast` is original text inspired by the grilling family of skills (`grilling`,
`grill-me`, and `grill-with-docs`, from `skills/productivity` and `skills/engineering`).

The originals are Copyright (c) Matt Pocock, licensed under the MIT license
(https://github.com/mattpocock/skills/blob/main/LICENSE).

## Rich Hickey — "Simple Made Easy" (Strange Loop 2011)

`design-for-simplicity/references/simple-made-easy-principles.md` is an original
summary of the ideas in Rich Hickey's talk "Simple Made Easy" (Strange Loop 2011),
credited to and linked from
[matthiasn/talk-transcripts](https://github.com/matthiasn/talk-transcripts/blob/master/Hickey_Rich/SimpleMadeEasy.md).
No transcript text is reproduced. The talk content belongs to its respective owners.

## Luke Hutchison — lukehutch/skills

The following skills contain original text built on ideas from
[lukehutch/skills](https://github.com/lukehutch/skills), commit `ac131e9` (the repository
has no releases). No upstream text is reproduced:

- `code-review-core`, `review`, `handle-reviews` — review checks and probes from `deep-code-review.md`, `review.md`, and `cross-review.md`
- `rust-standards` (including `ASYNC-AND-UNSAFE.md`), `code-standards`, `project-setup` — rules and lint policy from `WRITING_GOOD_RUST.md`

The originals are Copyright (c) 2026 Luke Hutchison, licensed under the MIT license
(https://github.com/lukehutch/skills/blob/main/LICENSE). The ideas taken from `review.md`
originate in a post by the X user tvykruta (https://x.com/tvykruta/status/2106138620780261842).

## Łukasz Strzępek — lstrzepek/obsidian-yt-transcript

`youtube-summary/transcript.py` ports the transcript download method of the YTranscript
Obsidian plugin ([lstrzepek/obsidian-yt-transcript](https://github.com/lstrzepek/obsidian-yt-transcript),
`src/youtube/fetch.ts` and `src/youtube/parse-captions.ts`) from TypeScript to Python.
The original is Copyright (c) 2023 Łukasz Strzępek, licensed under the MIT license
(https://github.com/lstrzepek/obsidian-yt-transcript/blob/master/LICENSE).
