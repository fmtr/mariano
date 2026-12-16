---
weight: 10
---

# How Mariano works

Consider the sentence *Peter loves thin Jane.* If you're looking for the object of *loves*, the next word is a poor guide. It's *thin*. If you're looking for the phrase *thin Jane*, the next word is exactly what you need.

Mariano keeps both ways of reading the sentence. The research question was whether an ordinary graph database could answer both kinds of question, even when they occur in the same search.

## One sentence, two paths

spaCy parses the text before indexing. Mariano makes a vertex for each **occurrence** of a word. If Peter appears twice, the graph has two Peters, each with its own position and grammatical relationships.

| Starting point | Edge | Destination | What it tells us |
| --- | --- | --- | --- |
| Document | `sentence` | Sentence | Where to look for context |
| Sentence | `root` | loves | Which word heads the sentence |
| loves | `dep_` of type `nsubj` | Peter | Who loves |
| loves | `dep_` of type `dobj` | Jane | Whom Peter loves |
| Jane | `dep_` of type `amod` | thin | Which word modifies Jane |
| loves | `seq` | thin | What follows *loves* |
| thin | `seq` | Jane | What follows *thin* |

The dependency edges form a tree within the sentence. Sequential edges run through it in reading order. Start at *loves*, follow the object edge to *Jane*, then take a single step **backwards** in reading order. Now you can check whether the object is the head of the phrase *thin Jane*.

Tokens also store the original spelling, lemma, grammatical tags, position and character offsets. For a head such as *Jane*, `text` gives the head alone and `text_phrase` collects the words of its dependency subtree in reading order. That difference matters when [extracting a location](examples/extraction.md).

## A query is an incomplete description

The indexer and the query language share three classes: `Document`, `Sentence` and `Token`. When indexing, `Document.from_spacy` builds a tree of objects describing what the parser found. `to_graph` writes that tree to the database. When searching, you build a smaller tree describing what you want to find.

`Token(lemma='love')` leaves the spelling open. `Token(lemma='love', text='loved')` fixes it. Add a child and you require a relationship; leave out the other children and they needn't match anything in particular. This is why an extra adverb doesn't spoil the acquisition example.

The functions in `mariano.helpers` construct those same objects. Python supplies the syntax, so a recurring pattern such as [a list of coordinated objects](examples/lists.md) can become an ordinary reusable function.

## From a pattern to a traversal

`get_query(g)` compiles the object tree into a Gremlin traversal. The compiler labels a candidate vertex with `as_`, follows an edge to check a child, then uses `select` to return to the candidate before checking the next child. That return step is crucial. Otherwise a search could check for an object of *Peter* instead of an object of *loves*.

| Pattern | Traversal strategy |
| --- | --- |
| A token property or a set of allowed values | `has` with equality or `within` |
| Required children | Follow each edge from the same labelled parent |
| `Phrase` | Walk `seq` backwards and forwards from a chosen head |
| `union` | Follow each matching branch |
| `alt` | Try branches and select a winner |
| `neg` and `opt` | Exclude a match or make it optional |
| `repeat` | Traverse repeatedly and emit intermediate matches |

The database executes the traversal. Mariano reads labels from each returned path to recover the bindings. `get_results_vertices` preserves graph identities, `get_results_vms` returns property maps and `get_results_cols` projects the names you marked with `@` into a pandas table. A single sentence can yield several rows.

The regression suite checks each example pattern twice: once against the generated traversal and again against matches from the graph. The [phrase walkthrough](examples/phrases.md) shows both. These examples establish what the language can express; they don't measure throughput or the accuracy of the underlying parser.

## What happens to a match?

A table is useful when a person wants to read the results. When another query needs them, the graph itself is a useful place to put them. [Queries as indexes](concepts.md) explores how the answers to one question could become the vocabulary of the next.
