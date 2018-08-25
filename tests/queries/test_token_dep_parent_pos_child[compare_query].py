
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'pos',
    'VERB'
).as_(
    'VERB_01'
).outE().hasLabel(
    'dep'
).inV().as_(
    '*Token*_01'
).outE().hasLabel(
    'dep'
).has(
    'type',
    'amod'
).inV().has(
    'dep',
    'amod'
).as_(
    'amod_01'
).select(
    '*Token*_01'
).select(
    'VERB_01'
)
