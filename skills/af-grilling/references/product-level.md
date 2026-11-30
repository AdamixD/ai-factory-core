# Product- and epic-level grilling

Applies on top of the steps of `af-grilling` when the work is a product, an epic,
or new or changed requirements, including a **change request** (a change to the
requirements after the baseline; `af-requirements`). Here grilling also sharpens the **domain model**:
the language of the product, kept in `docs/GLOSSARY.md` and
`docs/domain-model.md`.

## During the session

- **Challenge against the glossary.** When a term conflicts with
  `docs/GLOSSARY.md`, say so at once: "The glossary defines X as A, but you seem
  to mean B. Which is it?"
- **Sharpen fuzzy language.** For a vague or overloaded term, propose one
  canonical term and name what it is distinct from.
- **Bridge the languages.** Source materials may be Polish, English or mixed;
  the repository is English. Until a term is settled, quote the concept in both
  languages with its source ("`receptura` (SRC-01@v1 §2) – *formula* or
  *recipe*?"). Choose the canonical English term by meaning, not by dictionary:
  a false friend is a question, never a default.
- **Probe with scenarios.** Invent concrete edge cases that force the boundaries
  between concepts into the open (who owns what, what happens when one of them
  is removed or changes state).
- **Cross-check the repository.** When the maintainer states how something works,
  check `docs/` and the code; surface contradictions.
- **Collect requirements.** Each capability or quality the product must have
  becomes a candidate FR or NFR row with an EARS acceptance criterion; record
  them with the `af-requirements` skill after the round settles them.

## Writing the glossary

Write a term the moment it is resolved; do not batch. Create the file when the
first term is resolved if it does not exist. Format of `docs/GLOSSARY.md`:

```markdown
| Term | Meaning | Source terms |
|---|---|---|
| formula | A product's composition: phases and their raw materials in percentages. | receptura (SRC-01@v1), formula (SRC-04@v1) |
| order | A customer's request for goods; owns its order lines. | – |
```

- One row per term, the term in lower case unless it is a proper name; rows in
  alphabetical order when the table is new, appended otherwise.
- One or two sentences of meaning in the language of the domain. The glossary
  is a glossary only: implementation, decisions and plans go elsewhere.
- A term that replaces another: keep the old one with "Use *new term*."
- **Source terms**: every word the materials use for this concept, in its
  original language and spelling, each with the first source that uses it
  (`SRC-NN@vN`), comma-separated; `–` when no source names it. This column is
  the trace from a Polish source to an English requirement; the meaning stays
  English.

`docs/domain-model.md` holds the relationships the glossary cannot: the main
concepts, their relationships and lifecycles (states and transitions), in prose
or a Mermaid diagram that uses glossary terms only. Update it when a session
changes a relationship or a lifecycle. After a change request, `af-requirements`
writes the GLOSSARY and domain model change in the same pull request as the
change request's row.

## After the product session

When the session settled the product's requirements (stage P0b), the next step is
the development plan: run the `af-roadmap` skill (the P0 → P1 gate).
