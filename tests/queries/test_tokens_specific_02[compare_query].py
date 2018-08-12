
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'lemma',
    'jane'
).has(
    'dep',
    'dobj'
).as_(
    'jane_01'
).choose(
    x.select(
        'jane_01'
    ),
    x.select(
        'jane_01'
    ),
    x.constant(
        []
    ).as_(
        'jane_01'
    )
).select(
    'jane_01'
)
