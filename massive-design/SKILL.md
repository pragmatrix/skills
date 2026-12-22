---
name: massive-design
description: Design work in a repository of the massive UI framework, from model to implementation hand-off. Use when designing a feature, an API, or types in massive, writing or revising one of its ADRs, or briefing an implementation of a design or of one ADR increment.
---

# massive design

Read the repository's `AGENTS.md`, `GLOSSARY.md`, `CONCEPTS.md`, and `ROADMAP.md` first: massive's rules for ADRs, terms, tuning values, and clients live there.

## Steps

1. **Model.** Run the `domain-modeling` skill on the design. List its new names and its new or changed [concepts](#concepts). Done when every roadmap problem the design solves is named, every word it uses is in the glossary or on the list of names, and every concept is in `CONCEPTS.md` or on the list of concepts.
2. **Compare.** Research each listed concept, as [Concepts](#concepts) describes. Done when each has its counterparts, or a note that none was found, and the user has a recommendation for each counterpart.
3. **Name.** Settle every new name with the user, as [Naming](#naming) describes, before any later step uses it. Done when the user has confirmed each name on the list.
4. **Decide.** Run the procedure of the `grill-fast` skill on the design's decisions. It is user-invoked, so read its `SKILL.md` in the skills folder beside this one. A name that comes up during a round goes through step 3, and a concept through step 2, before the round uses it. Done when the user has confirmed grill-fast's ledger.
5. **Write.** Write the ADR yourself instead of delegating it, because only this session holds every settled decision. Its structures section states the design as types and signatures with doc comments. Done when every name in the ADR is in the glossary or on the confirmed list, every ledger entry is in the ADR, and every new or changed concept is in `CONCEPTS.md` and links the ADR.
6. **Hand off.** Every implementation goes through this step, including each increment of an already written ADR, because an increment brings state the ADR leaves open. Before it starts:
   - Settle the increment's types and signatures as stubs that compile: every new type, record field, and private function, each with a doc and a name confirmed in step 3.
   - Settle the review findings that touch the code the increment builds on, and apply their fixes.

   The brief names the stubs to fill, the ADR sections that decide them, and the tests the ADR's verification list asks for, instead of whole files to read. It asks the implementer to report every name it introduced, every deviation from the ADR or the stubs, and every gap in the ADR it filled. Done when each reported name has gone through step 3 and each filled gap through step 4, and the ADR records the answers.

## Naming

- **Scope.** A name is every word a reader of the design or the code meets: domain terms, internal types, fields, modules, the concepts functions name, and the words comments and documents use for them. A renamed term counts too.
- **Proposal.** Present new names in one table: the name, its meaning in one sentence, the alternatives, and the collisions found. Recommend one name per row.
- **Collisions.** A word is taken when `GLOSSARY.md` defines it or lists it under _Avoid_, or when the code already uses it for another concept; search for it as a whole word, such as `rg -wi <word>`. A word with a domain sense elsewhere, such as a row of a matrix, is taken for internal types as well.
- **Metaphor.** Say what the word implies beyond its definition, such as columns for "row" or a door into another place for "portal", and keep it only when the design has that property.
- **Recording.** Domain terms go into `GLOSSARY.md`, and internal names into the ADR's structures section only.

## Concepts

- **Concept.** A mechanism the design relies on, which usually spans several glossary terms and states rules across them, such as following: a follower, its leader, an entry, and the fallback when the leader is missing.
- **Research.** As soon as a concept is named, research it in a background `researcher` subagent. It looks for the same mechanism in specifications (CSS, the DOM, view transitions), browser engines, UI frameworks (SwiftUI, Jetpack Compose, Flutter, React), and game engines, and returns each counterpart's name, how it works, how it handles the edge cases the design faces, and a source.
- **Notify.** Tell the user about every counterpart unprompted, with one of three recommendations: adopt it fully (its name and its rules), adapt it (name each difference and why the design needs it), or keep the design's own (say why the counterpart does not fit). An established name for the same mechanism wins over a new one, unless its rules differ.
- **Recording.** `CONCEPTS.md` sits next to `GLOSSARY.md` and is created with its first concept. It links to glossary terms and ADRs instead of restating them. Each concept is one section:

  ```markdown
  ## <Concept>
  **Solves:** <the problem, in one sentence>
  **Terms:** <links to the GLOSSARY.md entries it combines>
  **How it works:** <a few sentences>
  **Rules:** <invariants, edge cases, and fallbacks>
  **Decided in:** <ADR links>
  **Elsewhere:** <counterpart>: <its name and mechanism, with a source link>. **Difference:** <what the design does differently, and why>
  ```

## Reviews

Review an ADR or a plan with the `review` skill in a subagent. Its brief names the scope, the effort, and the decisions the user settled, and leaves out suspected findings, because those anchor the reviewer on the author's view.
