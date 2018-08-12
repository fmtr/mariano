
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'pos',
    P.within('PROPN', 'NOUN')
).has(
    'tag',
    P.within('NNP', 'NNP')
).has(
    'lemma',
    P.within('jane', 'peter')
).has(
    'orth',
    P.within('Jane', 'Peter')
).has(
    'dep',
    P.within('dobj', 'nsubj')
).as_(
    "['Peter', 'Jane']_01"
).choose(
    x.select(
        "['Peter', 'Jane']_01"
    ),
    x.select(
        "['Peter', 'Jane']_01"
    ),
    x.constant(
        []
    ).as_(
        "['Peter', 'Jane']_01"
    )
).select(
    "['Peter', 'Jane']_01"
)
