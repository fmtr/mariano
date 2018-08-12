
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'pos',
    'VERB'
).as_(
    'VERB_01'
).choose(
    x.select(
        'VERB_01'
    ),
    x.select(
        'VERB_01'
    ),
    x.constant(
        []
    ).as_(
        'VERB_01'
    )
).select(
    'VERB_01'
)
