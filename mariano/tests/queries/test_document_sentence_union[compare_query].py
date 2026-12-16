
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Document'
).as_(
    '*Document*_01'
).union(
    x.outE().hasLabel(
        'sentence'
    ).inV().hasLabel(
        'Sentence'
    ).as_(
        '*Sentence*_01'
    ).outE().hasLabel(
        'root'
    ).inV().hasLabel(
        'Token'
    ).has(
        'lemma',
        'love'
    ).as_(
        'love_01'
    ).outE().hasLabel(
        'dep_'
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
        '*Sentence*_01'
    ),
    x.outE().hasLabel(
        'sentence'
    ).inV().hasLabel(
        'Sentence'
    ).as_(
        '*Sentence*_02'
    ).outE().hasLabel(
        'root'
    ).inV().hasLabel(
        'Token'
    ).has(
        'lemma',
        'hate'
    ).as_(
        'hate_01'
    ).select(
        '*Sentence*_02'
    )
).as_(
    'Union(*Sentence*_*Sentence*)_01'
).select(
    'Union(*Sentence*_*Sentence*)_01'
).select(
    '*Document*_01'
)
