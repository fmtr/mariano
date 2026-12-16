
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Token'
).as_(
    '*Token*_01'
).union(
    x.outE().hasLabel(
        'dep_'
    ).has(
        'type',
        'nsubj'
    ).inV().hasLabel(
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
    x.outE().hasLabel(
        'dep_'
    ).has(
        'type',
        'dobj'
    ).inV().hasLabel(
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
    'Union(peter_jane)_01'
).select(
    'Union(peter_jane)_01'
).select(
    '*Token*_01'
)
