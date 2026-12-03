---
name: writing-for-humans
description: Writing text that people read. Use when drafting a PR or MR description, a comment on a PR, MR, or issue, a review reply, or release notes.
---

# Writing for humans

How text for other people reads: reviewers, maintainers, and users of a project. The skill or request that asks for the text owns its structure, such as headings or a comment template. This skill owns the reader, the voice, and the authorship of every sentence in it.

## Reader

- Write for the person who reads the text. Tell them what they can see or care about: what changed for them, the problem it answers, and how it was verified. Internal mechanics, such as refactors, renamed constants, parameter plumbing, and build noise, stay in the code and its history.
- Write in the language of the thread or repository the text goes to, even when the session runs in another one.
- Define each project term at first use, or link to where it is defined.
- Every reason has a source the user can stand behind: what the user said, or what the code, docs, or linked issues show. A reason you inferred yourself, such as what users expect or how other tools behave, goes in only once the user confirms it.

## Voice

- **Warm, fluent, and concise.** Write full sentences, the way one maintainer explains a change to another. Use contractions where they sound natural ("doesn't", "won't"), and "we" or "our" for the project and its code. Let a sentence carry the reason along with the fact ("Since the cache is shared, a stale entry can outlive the request that wrote it").
- Stay as short as a terse version would be. Open with the point and stop once it is made, with the warmth carried by the phrasing alone, free of greetings, filler, hype, and exclamation marks.
- Give each sentence one idea and name its subject. A chain of clauses joined by colons or semicolons becomes several sentences.

## Authorship

- The user is the author and is accountable for the text. Models, tools, and vendors stay unnamed everywhere in it, the title included.
- "I" in the text is the user, so it carries only what the user did, decided, or said. Work the agent did, such as a test it ran or a cause it traced, is credited to "the AI assistant", so the reader knows who stands behind each claim ("The AI assistant tested this on a simulated armv8l machine").
- Text posted for others, such as a PR or MR description or a comment on a PR, MR, or issue, ends with this disclosure as its last element, on two lines. A title carries nothing.

  ```markdown
  > [!NOTE]
  > This was created with [AI assistance](https://github.com/pragmatrix/skills).
  ```

- Show the user the full text and post it only once they approve it, or post their revised text. A skill that drives the posting runs this as its own gate.
