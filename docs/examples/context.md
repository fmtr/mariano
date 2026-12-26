---
weight: 20
---

# From a word to its context

In *Mike loved Amanda* and *Peter loves football*, the verbs have different spellings but share the lemma *love*. Which one you ask for depends on what you want to hold constant.

| Pattern | What has to match |
| --- | --- |
| `word('loved')` | Spelling, ignoring case |
| `word_cs('loved')` | Exact spelling and case |
| `lemma('love')` | Dictionary form |
| `lemma('love', tense=Tense.PAST)` | Dictionary form and a past-tense tag |
| `lemma('love', children=[word(dep=Dep.DOBJ)])` | A form of *love* with a direct object |

The functions come from `mariano.helpers`. Import `Dep`, `Pos`, `Tag` and `Tense` from `mariano.labels` for dependency roles, parts of speech, fine-grained tags and tense. For example, `Pos.VERB` includes multiple forms, while `Tag.VBD` specifically identifies a past-tense verb. Their arguments describe the token to find, not a sequence of parsing instructions. For example, `word(dep=Dep.DOBJ)` leaves the word completely unspecified. It's the relationship with the verb that matters.

## Change the scope

The token query can match a verb inside a subordinate clause. To require it at the sentence root and keep the containing document, wrap the pattern in `sentence()` and `document()`:

```python
--8<--
mariano/examples/queries/context.py
--8<--
```

<!-- results document_sentence_complex Sentence=*Sentence*_01|Root=love_01|Child=jane_01 -->

This test doesn't say what Jane's role must be. A sentence in which Jane is the subject could match too. The [phrase query](phrases.md) makes that role explicit.
