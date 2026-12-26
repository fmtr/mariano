# Mariano

*Alice acquired Atlas* and *Atlas acquired Alice* contain exactly the same words. If you're building a list of acquisitions, getting the words right and the direction wrong is about as useful as missing the sentence altogether.

Mariano is an experiment in answering **who did what to whom** with a general-purpose graph database. Could a text mining engine leave storage and query execution to the database, and concentrate on how to describe a linguistic pattern?

> [!NOTE]
> I built the core of Mariano in the summer of 2018, a few months before the [BERT paper](https://arxiv.org/abs/1810.04805) appeared that October. I came to NLP through computational linguistics, particularly formal syntax and semantics. What interested me was how much of a sentence's meaning I could recover by asking precise questions about its structure.
>
> I'm sharing Mariano as a working example of that approach to text mining, not as a competitor to today's large language models.

Here's an active-voice pattern in Mariano's Python query language:

```python
from mariano.helpers import lemma, word
from mariano.labels import Dep

query = lemma('acquire', children=[
    word(dep=Dep.NSUBJ) @ 'Acquirer',
    word(dep=Dep.DOBJ) @ 'Target',
])
```

The two names are columns in the result. Given *Alice acquired Atlas. Alice recently acquired Delta. Atlas acquired Orion.*, `query.get_results_cols(g)` on the indexed graph returns these pairs:

| Acquirer | Target |
| --- | --- |
| Alice | Atlas |
| Alice | Delta |
| Atlas | Orion |

“Recently” makes no difference: both participants still depend on the same verb. *Delta was acquired by Alice* expresses the same event differently. This pattern misses it, which illustrates both the precision and the limits of searching by grammar.

Mariano stores spaCy's grammatical analysis alongside the original word order. Its compiler translates Python patterns into Gremlin traversals. You can follow a grammatical relationship, check an exact phrase and collect selected parts of a match in one query.

## Queries as indexes

What interested me most was what the **next** query could take for granted. Once a query recognises acquisitions, why should anyone looking for repeat acquirers have to know what a direct object is?

The idea was to write matches back into the graph. One query could create `acquired` relationships, another could use those to identify repeat acquirers, and a third could ask which repeat acquirers had themselves been acquired. Each layer would give the next one a simpler vocabulary. The database could index the new structure so later searches could start there rather than repeat the linguistic analysis.

Each definition would be replaceable. Add support for passive sentences, rebuild the acquisition index and the layers that depend on it, and the question about repeat acquirers stays exactly the same. Mariano demonstrates the first step with concept annotations. The general system of replaceable indexes was the research direction.

## Documentation

[Read the documentation](https://fmtr.link/mariano/doc) for the [design](https://fmtr.github.io/mariano/design/), [worked queries](https://fmtr.github.io/mariano/examples/) and [experiment in indexing matches](https://fmtr.github.io/mariano/concepts/).

To try the examples against a fresh graph, use the embedded setup below and run `uv run --locked python -m mariano.examples`.

## Run the tests

Run `uv sync --locked` to install the development dependencies, including JPype.

For an in-process run, install a local JDK and extract the JanusGraph 1.2.0
binary distribution. Set `JAVA_HOME` to the JDK directory if Java is not already
discoverable, and set `MARIANO_JANUSGRAPH_LIB` to the distribution's `lib/`
directory. Then run:

```bash
uv run --locked python -m pytest -q
```

Both tox environments pass these variables through. For test runs, you can also
put both paths in a local `.janusgraph.toml` at the repository root, using the
same uppercase keys and quoted absolute paths. Environment variables take precedence. Embedded mode
uses a fresh in-memory graph; it needs neither a running database nor Podman.
Without `MARIANO_JANUSGRAPH_LIB`, tests use a running Gremlin server on port
8182. Use a disposable server: the test fixture clears its graph.

