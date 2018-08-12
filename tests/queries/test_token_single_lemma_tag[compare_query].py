
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'tag',
    'VBZ'
).has(
    'lemma',
    'love'
).as_(
    'love_01'
).choose(
    x.select(
        'love_01'
    ),
    x.select(
        'love_01'
    ),
    x.constant(
        []
    ).as_(
        'love_01'
    )
).select(
    'love_01'
)
