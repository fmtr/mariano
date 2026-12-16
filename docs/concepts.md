---
weight: 30
---

# Queries as indexes

A saved query lets you ask the same question again. **An index built from its answers lets you ask a different question.** The idea behind Mariano was to let each query add something to the graph that the next query could treat as familiar vocabulary.

## The first step: annotate occurrences

A cellar might appear in a document as *a cellar*, *the basement* or *an underground room*. Each search could spell out the alternatives. What if the first search left something in the graph for the next one to use?

The experimental `annotate` function takes a pattern and a name. On the [storage example](examples/extraction.md), the following test links both occurrences of *cellar* and the head *room* to one concept.

```python
--8<--
mariano/tests/test_examples.py:5:9
mariano/tests/test_examples.py:43:
--8<--
```

The last traversal starts at the concept and follows incoming `denotes` edges. It doesn't need to know that one of the names was a two-word expression. The two occurrences of *cellar* stay distinct, so each can still lead back to its own sentence.

!!! note "This experiment writes to the graph"

    Repeating the annotation doesn't add duplicate links. Narrowing a pattern later doesn't remove previous links. The equivalence is supplied by the author, not inferred by the parser. An underground room needn't actually be a cellar.

## Build one question on another

Suppose a collection of reports contains three sentences:

> Atlas acquired Orion. Delta was acquired by Atlas. Meridian acquired Atlas.

**Which repeat acquirers were themselves acquired?** The answer is Atlas. To get there from the words alone, you have to recognise two grammatical constructions, connect mentions of the same company across sentences and count distinct targets. Imagine doing that work once, in stages, and keeping each result in the graph.

| Query | What it adds to the graph | What the next query can take for granted |
| --- | --- | --- |
| Which mentions refer to the same company? | Company vertices linked to their mentions | The three mentions of Atlas identify one company. |
| Who acquired whom? | `acquired` edges from buyer to target | Atlas acquired Orion and Delta, regardless of word order. |
| Who acquired at least two distinct companies? | Membership of the `RepeatAcquirer` category | Atlas qualifies without having to count its targets again. |
| Which repeat acquirers were themselves acquired? | A result that could itself become another index | Atlas qualifies because it has an incoming `acquired` edge from Meridian. |

By the last step, the query only needs a category and a relationship. It has no reason to know that the evidence came from English sentences.

## Why this could be faster

There are two senses of *index* here. Writing a query's results back into the graph **materialises** a new category or relationship. The database can then maintain a **lookup index** on properties of the new vertices or edges. For example, an indexed category name could take a search straight to `RepeatAcquirer`. From there it could follow membership links and check incoming acquisitions, without visiting a single word.

The trade-off is extra storage and work when the source material or definitions change. The potential saving comes from many searches sharing the same intermediate results. Mariano hasn't benchmarked that trade-off.

## Replace a definition without rewriting the questions

Suppose the first acquisition query only recognises active sentences. It misses Delta, so Atlas doesn't qualify as a repeat acquirer. Replace the definition of `acquired` with one that also recognises passive sentences. Rebuild its edges and the categories that depend on them. Atlas now appears in the final answer **without changing either of the last two queries**.

You could just as easily change the threshold for `RepeatAcquirer` from two targets to three. This time the acquisition edges stay intact. Only the category and anything derived from it need rebuilding.

The important distinction is between a name that other queries can rely on and the rule that currently defines it. Each rule could be revised independently as long as it still provides the same kind of vertex or relationship.

!!! note "Research direction"

    Mariano implements the concept annotation experiment above. A general system of replaceable indexes would also need to track which rule produced each result, retire obsolete matches and refresh dependent layers while preserving the source evidence.

## Other research questions

* **Could similar words suggest new patterns?** Vocabulary vectors could propose candidates for a concept, or rank matches by their unmatched context. The experimental `rank=True` path needs static word vectors, which the bundled small model doesn't supply.
* **Could semantic roles bridge different sentence structures?** An agent and a patient can stay the same even when the grammatical subject changes. A role labeller would provide another source of edges to compare with explicit rules.
* **Could readers inspect the evidence in the original document?** Token offsets refer to indexed text. Highlighting a formatted document would also need a mapping from that text back to the original markup.
* **Could indexing run offline?** Serialising the graph for bulk import could reduce database round trips. The existing token GraphSON sketch isn't a complete document loader.

Return to [How Mariano works](design.md).
