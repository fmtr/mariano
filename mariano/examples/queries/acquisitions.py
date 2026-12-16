from mariano.labels import Dep
from mariano.helpers import lemma, word


text = '''
Alice acquired Atlas. Alice recently acquired Delta.
Atlas acquired Orion. Delta was acquired by Alice.
'''


def acquisitions():
    """

    Extract the two participants in an active acquisition clause.

    """
    return lemma('acquire', children=[
        word(dep=Dep.NSUBJ) @ 'Acquirer',
        word(dep=Dep.DOBJ) @ 'Target',
    ])
