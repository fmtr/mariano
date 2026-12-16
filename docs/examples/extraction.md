---
weight: 10
---

# Extract columns from a sentence

A search for *acquire* tells you which sentences to read. To ask who acquired more than one target, you need something else: a pair of names for each event.

```python
--8<--
mariano/examples/queries/acquisitions.py
--8<--
```

`lemma` accepts different forms of the verb. Each `word` leaves the spelling entirely open and instead specifies a role. `@` gives that part of the match a column name. With the sample text indexed, `acquisitions().get_results_cols(g)` gives these rows:

| Acquirer | Target |
| --- | --- |
| Alice | Atlas |
| Alice | Delta |
| Atlas | Orion |

Read down the first column and Alice occurs twice. Read across the table and Atlas plays a different role in two events. The passive sentence adds no row: the query requires an active subject and a direct object. It doesn't establish that two identical names refer to the same entity.

## Choose how much text to return

Now consider *Brian kept wine in his underground room*. The grammatical answer to “in what?” is *room*. For a reader, *his underground room* is more useful.

```python
--8<--
mariano/examples/queries/storage.py
--8<--
```

The location isn't a direct child of *kept*. The query first follows the preposition *in*, then its object. The output function changes what gets displayed without adding a constraint to the match.

| Person | Item | Location |
| --- | --- | --- |
| Brian | wine | his cellar |
| Brian | wine | his underground room |

The sentence with *near* contains the same person, item and location as the first sentence but describes a different relationship. Filtering by preposition keeps it out of the results.

Next: [What if one verb has several objects?](lists.md)
