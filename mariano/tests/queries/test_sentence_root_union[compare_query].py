
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Sentence'
).as_(
    '*Sentence*_01'
).union(
    x.outE().hasLabel(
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
    ),
    x.outE().hasLabel(
        'root'
    ).inV().hasLabel(
        'Token'
    ).has(
        'lemma',
        'hate'
    ).as_(
        'hate_01'
    )
).as_(
    'Union(love_hate)_01'
).select(
    'Union(love_hate)_01'
).select(
    '*Sentence*_01'
)
