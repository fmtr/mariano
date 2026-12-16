---
weight: 20
---

# Explore the queries

Start with [extracting columns](extraction.md) to see what a query returns. The remaining examples change one feature of a search at a time.

| Question | What to try |
| --- | --- |
| Does *loved* count as *love*? | [Words, roles and context](context.md) |
| What if an object is a whole phrase? | [Combine word order and grammar](phrases.md) |
| How far down a list should the search go? | [Follow repeated relationships](lists.md) |
| Which of several matches should win? | [Choose or exclude matches](choices.md) |
| Can a match make the next search easier? | [Index a concept](../concepts.md) |

The tables in the grammar walkthroughs show the regression suite's CSV results with internal labels shortened and position suffixes omitted where they don't distinguish occurrences. A row represents a matching path, so two rows can come from the same sentence.

!!! warning "Use a disposable graph"

    `python -m mariano.examples` uses a fresh in-memory graph. The remote test helper `setup_graph()` and the loader `load_documents()` clear the graph when indexing. Don't run the generated traversal fixtures as scripts against a server you want to keep.
