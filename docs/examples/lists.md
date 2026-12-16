---
weight: 40
---

# Follow a list beyond its first object

> Peter loves rugby, cakes, woodpeckers and nice beer.

Ask for the direct object of *loves* and the parse gives you *rugby*. That's a perfectly good grammatical answer and a rather poor account of Peter's interests. The other objects are attached to one another through conjunctions.

```python
--8<--
mariano/examples/queries/lists.py
--8<--
```

`coordinated` combines two paths. `ident()` keeps the current word, *rugby*. `repeat(word(dep=Dep.CONJ))` follows conjunctions and emits each word it reaches. An optional adjective is checked at **each** of those words. Without `opt`, only the beer would survive in this sentence.

| Object | Description |
| --- | --- |
| rugby | |
| cakes | |
| woodpeckers | |
| beer | nice |

## How much does depth matter?

Two regression queries ask a broader question: which descendants of *love* have an adjective child? They follow any dependency, not just conjunctions. Compare `test_repeat_x1` and `test_repeat_unlimited` in the following source.

```python
--8<--
mariano/tests/test_containers.py:1:2
mariano/tests/test_containers.py:118:144
--8<--
```

=== "One step"

    <!-- results repeat_x1 Verb=love_01|First step=*Token*_01|Modified word=Repeat(*Token*_ADJ)_01|Adjective=ADJ_01 -->

=== "Unlimited"

    <!-- results repeat_unlimited Verb=love_01|First step=*Token*_01|Modified word=Repeat(*Token*_ADJ)_01|Adjective=ADJ_01 -->

The extra row tells the story: the first step was *rugby*, but the adjective belonged to *beer*. A wider window around *loves* could have found *nice* too. It wouldn't tell you what was nice.

An alternative design would copy the direct-object role onto coordinated terms during indexing. Following the path at query time keeps that inference separate from the original parse.

Next: [Choose between competing matches](choices.md).
