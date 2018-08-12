
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'dep',
    'amod'
).as_(
    'amod_01'
).choose(
    x.select(
        'amod_01'
    ),
    x.select(
        'amod_01'
    ),
    x.constant(
        []
    ).as_(
        'amod_01'
    )
).select(
    'amod_01'
)
