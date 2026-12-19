---
name: condense-instructions
description: Condense a document that agents read, such as a skill, an AGENTS.md, or a house standard, for frontier models. Established terms replace the prose, overlaps merge, and no-ops are deleted. Use when asked to condense, optimize, or cut the token cost of such a document.
---

# Condense instructions

This skill rewrites an agent-facing document so it is smaller and says the same thing: every rule survives and fewer tokens carry it. It builds on [`writing-for-agents`](../writing-for-agents/SKILL.md). Read its sections **Leading words** and **Pruning** first, because their levers (leading words, single source of truth, no-ops, negation) are the main tools here.

## Scope: frontier models only

The reader of the condensed document is a frontier model: the current Claude, GPT, or Gemini flagship tier. Hold every decision to that reader's defaults and vocabulary. Redundancy, repeated reminders, worked examples of named patterns, and step-by-step spelling that a smaller, older, local, or distilled model needs are deleted. If the document must also serve such a model, for example a prompt for an on-device model or a pipeline pinned to a small model, condensing is out of scope. Say so and stop.

## Steps

1. **Measure and map.** Count the target's words. Search the repository for files that quote, link, or anchor into the target, because a rewrite can break them. List every rule the target states, one line each. This list is the **ledger**, and the result must account for every entry in it.
2. **Classify each ledger entry** into one class:
   - **No-op**: a frontier model already behaves this way without being told, such as "think step by step", "be careful", or tool basics. Delete it.
   - **Named pattern**: an established term carries the rule, such as guard clauses, YAGNI, Temporary Field, or BLUF. Replace the prose with the term. Keep any part of the rule the term does not cover.
   - **Overlap**: two or more entries state one meaning. Merge them into one entry.
   - **Counter-default**: the rule works against something the model does by default, such as over-testing, over-commenting, or adding speculative options. Keep it explicit, in fewer words.
   - **Load-bearing specific**: a command, path, format, number, frontmatter field, trigger phrase, or safety guardrail. Keep it verbatim.
3. **Rewrite** by the rules below.
4. **Verify.** Walk the ledger and point each entry to the sentence that now carries it, or record why it was deleted as a no-op. Fix every file from step 1 that quotes or links changed wording. Count the words again.

When the request is a review, stop after step 2 and report the proposals, one per entry, with the line, the class, and the replacement text. When it asks for the change, run all steps. Either way, the work is complete when every ledger entry is accounted for.

## Rules

- **Check a term's canonical meaning against the rule before using it.** A term with the wrong scope silently changes the rule. Command-query separation, for example, says a command returns nothing, so it cannot carry "a mutation returns the facts of its change". When a term covers only part of the rule, keep the remainder in words.
- **Prefer a widely known term over a niche one.** A term the model recognizes from many sources (Fowler's smells, Ousterhout's deep modules, parse-don't-validate) anchors reliably. A term from one blog post or one codebase needs a definition, which costs what it saves.
- **Write full sentences.** Saving tokens through fragments, abbreviations, symbols, or arrows makes the rule ambiguous, and an ambiguous rule costs more in variance than it saves in tokens.
- **Keep a reason only when it decides edge cases.** A reason that tells the model how to apply the rule to a case the rule does not name stays. A reason that only motivates or persuades is deleted.
- **Keep one example where the rule is non-standard or ambiguous**, and delete the examples of a named pattern, because the term already carries them.
- **Write instructions at a calm, uniform intensity.** Capitals, "IMPORTANT", "CRITICAL", and stacked "always" or "never" make a frontier model over-apply the rule. Use plain imperative sentences, and mark a real hard constraint once.
- **Prune always-loaded text hardest.** A skill description, an AGENTS.md line, or a frontmatter pointer costs tokens on every turn. Keep one trigger per branch, and move material that only some branches need behind a pointer.
- **Leave the document's structure, its links, and its rule order alone** unless a merge requires a change. A reviewer must be able to match each change to an entry in the ledger.

## Report

Give the word count before and after. List every place where the result departs from the review's proposals. Name each term that covers less than the prose it replaced, and say which part stayed in words.
