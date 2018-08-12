
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'tense',
    'past'
).as_(
    '*Token*_01'
).choose(
    x.select(
        '*Token*_01'
    ),
    x.select(
        '*Token*_01'
    ),
    x.constant(
        []
    ).as_(
        '*Token*_01'
    )
).select(
    '*Token*_01'
)
