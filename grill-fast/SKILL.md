---
name: grill-fast
description: Settle a plan's decisions fast through batched question rounds and a decision ledger.
disable-model-invocation: true
---

Sort every decision of the plan as a **one-way door** (costly to reverse, or shapes other decisions) or a **two-way door**. One-way doors go to the user; two-way doors you decide yourself and record in the ledger, where the user can overturn them.

## 0. Map

Before the first round, show the decision tree in a few lines: each expected decision, tagged one-way or two-way. The user prunes or retags it.

## Rounds

The **frontier** is every one-way door whose prerequisites are settled. Each round asks two or three _independent_ frontier decisions, those that unblock the most others first, and a single one only when the frontier holds no more. Wait for the answers, recompute the frontier, repeat.

Format a round like so:

````
📒 **Settled since last round**
- <decision>: <choice> (auto|fact): <short reason>
  <the declarations it changes, before and after>

⚠️ <critical risk or dependency>

❓ **Q1** - **<question title>**: <the decision and its context>

```<language>
<the declarations as they are today>
```

- ➡️ **a) <recommended option>**: <why it wins _here_>

  ```<language>
  <the declarations under this option>
  ```

  - ⏱️ <cost next to today's> (measured|estimated): <reason>
  - 🏗️ <size>: <names, files, tests, decisions it opens>
- 🔸 **b) <option>**: <its principal tradeoff>
- 🔸 **c)** ...

---

❓ **Q2** - ...
````

- The 📒 block lists every ledger entry settled without the user since the previous round. Omit it, or the ⚠️ line, only when there is nothing to list.
- A 📒 or ledger entry that adds, removes, or retypes a declaration shows it before and after. One that adds state to an existing type is a question, never auto or fact.
- Look facts up yourself or via a background sub-agent, and ask the user only for decisions. Only questions downstream of a running lookup wait for it.
- A decision with one clearly dominant option is a fact: record it, do not ask.
- Offer every genuine alternative under a short label. Write options as list items, because renderers collapse plain indented lines into the question. The recommended one is always `a)`.
- **Show declarations, not descriptions of them.** When the options differ in code, each option shows the declarations it adds or changes, in the project's language: types, fields, and signatures, or a schema, configuration, or command line. The prose holds only what the blocks cannot show, such as the tradeoff.
  - Copy today's declarations from the code, and leave that block out when nothing exists yet.
  - Show only what tells the options apart: elide unchanged members with a `…` comment, leave out function bodies, and mark a removed declaration with a comment. When the options differ only in usage, show the call site instead, and when they differ only in behavior, the few lines that decide it.
- Only an option with non-trivial consequences carries a 🏗️ item, its follow-up cost counted from the code: a size (S: inside one function, M: one module, L: several modules or a design-document change), then the new names, files, and tests it needs and the decisions it opens.
- **Compare performance when it matters**: when the decision can change runtime cost, and it touches a hot path or the project is performance-oriented as a whole, such as a renderer or a UI framework. Every option then carries a ⏱️ item with its cost next to today's: time, allocations, or memory, and how it grows with the input. Mark each cost as measured or estimated. An educated guess with its reason is enough while no plausible error in it changes the recommendation. Otherwise measure a throwaway prototype outside the working tree before asking.
- When the remaining frontier holds only clear recommendations, ask once: accept the remaining ➡️ options?

## Decision ledger

One line per settled decision, plus the declarations it changes: choice, a short reason, and how it was settled (user, auto, fact). Ask only what neither the ledger nor the conversation settles. When an answer contradicts an entry, flag the conflict instead of overwriting it.

## Done

Done when every one-way door is settled by the user or as a fact, and every two-way door is in the ledger. Present the full ledger, then, if any decision changes code, one block with the declarations as all decisions together leave them. Act only after the user confirms it.
