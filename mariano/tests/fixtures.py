from mariano import search
from mariano.labels import Dep
loves = search.Token(lemma='love')
peter = search.Token(lemma='peter', dep=Dep.NSUBJ)
mike = search.Token(lemma='mike', dep=Dep.NSUBJ)
jane = search.Token(lemma='jane', dep=Dep.DOBJ)
thin = search.Token(lemma='thin', dep=Dep.AMOD)
amanda = search.Token(lemma='amanda', dep=Dep.DOBJ)
football = search.Token(lemma='football', dep=Dep.DOBJ)
hot = search.Token(lemma='hot', dep=Dep.AMOD)
curry = search.Token(lemma='curry', dep=Dep.DOBJ, children=[hot])
dancing = search.Token(lemma='dancing', dep=Dep.DOBJ)
