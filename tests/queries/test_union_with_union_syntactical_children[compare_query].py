
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().union(
    x.has(
        'lemma',
        'curry'
    ).as_(
        'curry_01'
    ),
    x.has(
        'lemma',
        'jane'
    ).has(
        'dep',
        'dobj'
    ).as_(
        'jane_01'
    )
).as_(
    'Union(curry_jane_Union(thin_hot))_01'
).select(
    'Union(curry_jane_Union(thin_hot))_01'
).union(
    x.outE().hasLabel(
        'dep'
    ).has(
        'type',
        'amod'
    ).inV().has(
        'lemma',
        'thin'
    ).has(
        'dep',
        'amod'
    ).as_(
        'thin_01'
    ),
    x.outE().hasLabel(
        'dep'
    ).has(
        'type',
        'amod'
    ).inV().has(
        'lemma',
        'hot'
    ).has(
        'dep',
        'amod'
    ).as_(
        'hot_01'
    )
).as_(
    'Union(thin_hot)_01'
).select(
    'Union(thin_hot)_01'
).select(
    'Union(curry_jane_Union(thin_hot))_01'
)
