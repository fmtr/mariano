
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Token'
).has(
    'lemma',
    P.within('jane', 'peter')
).has(
    'text',
    P.within('Jane', 'Peter')
).has(
    'pos',
    P.within('PROPN', 'NOUN')
).has(
    'tag',
    P.within('NNP', 'NNP')
).has(
    'dep',
    P.within('dobj', 'nsubj')
).as_(
    "['Peter', 'Jane']_01"
)
