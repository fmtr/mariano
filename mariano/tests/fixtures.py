from mariano import search

loves = search.Token(lemma='love')
peter = search.Token(lemma='peter', dep='nsubj')
mike = search.Token(lemma='mike', dep='nsubj')
jane = search.Token(lemma='jane', dep='dobj')
thin = search.Token(lemma='thin', dep='amod')
amanda = search.Token(lemma='amanda', dep='dobj')
football = search.Token(lemma='football', dep='dobj')
hot = search.Token(lemma='hot', dep='amod')
curry = search.Token(lemma='curry', dep='dobj', children=[hot])
dancing = search.Token(lemma='dancing', dep='dobj')