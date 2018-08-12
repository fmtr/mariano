
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'lemma',
    'peter'
).has(
    'dep',
    'nsubj'
).as_(
    'peter_01'
).choose(
    x.select(
        'peter_01'
    ),
    x.select(
        'peter_01'
    ),
    x.constant(
        []
    ).as_(
        'peter_01'
    )
).select(
    'peter_01'
)
