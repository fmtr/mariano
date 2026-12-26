from mariano.helpers import lemma, repeat, word
from mariano.labels import Pos


def modified_descendants(limit=None):
    adjective = word(pos=Pos.ADJ)
    descendant = repeat(word(), children=[adjective], limit=limit)
    return lemma('love', children=[descendant])
