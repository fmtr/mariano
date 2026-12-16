from mariano.labels import Dep
from mariano.helpers import lemma, noun, word


text = '''
Brian kept wine in his cellar. Brian kept wine in his underground room.
Brian kept wine near his cellar.
'''


def storage():
    """

    Return the whole location phrase, including modifiers of its head noun.

    """
    location = noun(dep=Dep.POBJ) @ 'Location'
    location.output = lambda token: token.text_phrase
    return lemma('keep', children=[
        word(dep=Dep.NSUBJ) @ 'Person',
        word(dep=Dep.DOBJ) @ 'Item',
        word('in', dep=Dep.PREP, children=[location]),
    ])
