
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Token'
).has(
    'lemma',
    P.within(['peter', 'jane'])
).has(
    'text',
    P.within(['Peter', 'Jane'])
).has(
    'pos',
    P.within(['NOUN', 'PROPN'])
).has(
    'tag',
    P.within(['NNP', 'NNP'])
).has(
    'dep',
    P.within(['nsubj', 'dobj'])
).as_(
    "['Peter', 'Jane']_01"
)
