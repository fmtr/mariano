
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().union(
    x.hasLabel(
        'Token'
    ).has(
        'lemma',
        'peter'
    ).has(
        'dep',
        'nsubj'
    ).as_(
        'peter_01'
    ),
    x.hasLabel(
        'Token'
    ).has(
        'lemma',
        'jane'
    ).has(
        'dep',
        'dobj'
    ).as_(
        'jane_01'
    )
).as_(
    'Union(peter_jane_thin)_01'
).select(
    'Union(peter_jane_thin)_01'
).outE().hasLabel(
    'dep_'
).has(
    'type',
    'amod'
).inV().hasLabel(
    'Token'
).has(
    'lemma',
    'thin'
).has(
    'dep',
    'amod'
).as_(
    'thin_01'
).select(
    'Union(peter_jane_thin)_01'
)
