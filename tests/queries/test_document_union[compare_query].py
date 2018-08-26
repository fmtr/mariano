
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().union(
    x.hasLabel(
        'Document'
    ).as_(
        '*Document*_01'
    ).outE().hasLabel(
        'sentence'
    ).inV().hasLabel(
        'Token'
    ).has(
        'lemma',
        'love'
    ).as_(
        'love_01'
    ).outE().hasLabel(
        'dep'
    ).inV().hasLabel(
        'Token'
    ).has(
        'lemma',
        'jane'
    ).as_(
        'jane_01'
    ).select(
        'love_01'
    ).select(
        '*Document*_01'
    ),
    x.hasLabel(
        'Document'
    ).as_(
        '*Document*_02'
    ).outE().hasLabel(
        'sentence'
    ).inV().hasLabel(
        'Token'
    ).has(
        'lemma',
        'hat'
    ).as_(
        'hat_01'
    ).select(
        '*Document*_02'
    )
).as_(
    'Union(*Document*_*Document*)_01'
).select(
    'Union(*Document*_*Document*)_01'
)
