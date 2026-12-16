from mariano.labels import Dep
from mariano.helpers import coordinated, lemma, opt, word


def preferences():
    """

    Extract each object of love, keeping terms without an adjective too.

    """
    adjective = word(dep=Dep.AMOD) @ 'Description'
    terms = coordinated(children=[opt(adjective)]) @ 'Object'
    return lemma('love', children=[
        lemma('peter', dep=Dep.NSUBJ),
        word(dep=Dep.DOBJ, children=[terms]),
    ])
