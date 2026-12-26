from mariano.helpers import alt, lemma, union, word
from mariano.labels import Dep, Take


def participants():
    peter = lemma('peter', dep=Dep.NSUBJ)
    jane = lemma('jane', dep=Dep.DOBJ)
    return word(children=[union(peter, jane)])


def preferred_participant(take=Take.FIRST):
    peter = lemma('peter', dep=Dep.NSUBJ)
    jane = lemma('jane', dep=Dep.DOBJ)
    return word(children=[alt(peter, jane, take=take)])
