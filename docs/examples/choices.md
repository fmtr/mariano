---
weight: 50
---

# Choose or exclude matches

In *Peter loves thin Jane*, the verb has two children that could satisfy a search for Peter **or** Jane. Should that produce two answers or one?

```python
from mariano import search
from mariano.labels import Dep, Take
--8<--
mariano/tests/fixtures.py:4:6
mariano/tests/test_containers.py:14:18
mariano/tests/test_containers.py:33:44
--8<--
```

For that sentence, the three result files record different selections:

| Operator | Selected child | Reason |
| --- | --- | --- |
| `Union` | Jane | The object matched |
| `Union` | Peter | The subject matched too |
| `Alternative` | Peter | The first branch in the query won |
| `Take.LONGEST` | Jane | *thin Jane* is longer than *Peter* |

`LONGEST_HEAD` compares only the head words: *Peter* is longer than *Jane*. Choose the unit you want to compare before deciding how to break a tie between patterns.

## Two meanings of negation

*Bill likes pie but not beer.* The parser attaches *not* to *beer*. To find what the sentence negates, ask for `search.Token(negated=True)`.

<!-- results token_negated Negated token=*Token*_01 -->

A different question is “What does Mike do, excluding forms of *love*?” Here **the query** excludes a pattern. Nothing in the sentence has to be grammatically negated.

```python
--8<--
mariano/tests/test_containers.py:90:95
--8<--
```

<!-- results not_with_syntactical_children Matching head=Not(love_mike_dobj)_01|Subject=mike_01|Direct object=dobj_01 -->

The query excludes *Mike loved Amanda*. It doesn't decide whether *dislikes* is the opposite of *loves*. That would require knowledge about meanings rather than grammatical structure.

Next: [Give several expressions a shared meaning](../concepts.md).
