
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'lemma',
    'love'
).has(
    'orth',
    'loved'
).as_(
    'loved_01'
).choose(
    x.select(
        'loved_01'
    ),
    x.select(
        'loved_01'
    ),
    x.constant(
        []
    ).as_(
        'loved_01'
    )
).select(
    'loved_01'
)
