from mariano.helpers import lemma, neg, word
from mariano.labels import Dep


def excluding_love():
    mike = lemma('mike', dep=Dep.NSUBJ)
    return neg('love', children=[mike, word(dep=Dep.DOBJ)])
