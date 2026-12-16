
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Token'
).has(
    'pos',
    'PROPN'
).as_(
    "['PROPN']_01"
)
