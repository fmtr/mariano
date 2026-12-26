---
weight: 30
---

# Combine word order and grammar

Look for Peter as the subject of *love* and Jane as its object, but only in the phrase *thin Jane*. A phrase search for the whole sentence would also force Peter and the verb to be adjacent. Here only *thin* and *Jane* need to be neighbours.

```python
--8<--
mariano/examples/queries/phrases.py
--8<--
```

`head=1` selects the second term, *Jane*, as the grammatical head. Jane is the word connected to the verb, even though *thin* comes first in the phrase.

<!-- results phrase_in_token Verb=love_01|Subject=peter_01|Phrase head=Phrase(thin_jane)_01|Modifier=thin_01|Object=jane_01 -->

## Read the generated traversal

`to_python(phrase_object().get_query(g))` from `mariano.tools` renders the Gremlin bytecode as Python. Here is the regression fixture without its connection setup.

```python
--8<--
mariano/tests/queries/test_phrase_in_token[compare_query].py:7:
--8<--
```

Follow the labels rather than reading every filter. The first `select('love_01')` returns to the verb after finding Peter. The traversal reaches Jane along an outgoing dependency edge. At `inE` it reverses direction, following an incoming `seq` edge to check *thin*. Finally it returns to Jane, so the phrase binds to its head.

Next: [Find a match at an unknown depth](lists.md).
