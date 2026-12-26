from mariano.helpers import lemma, phrase
from mariano.labels import Dep


def phrase_object():
    peter = lemma('peter', dep=Dep.NSUBJ)
    thin = lemma('thin', dep=Dep.AMOD)
    jane = lemma('jane', dep=Dep.DOBJ)
    thin_jane = phrase(thin, jane, head=1)
    return lemma('love', children=[peter, thin_jane])
