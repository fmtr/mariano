
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().not_(
    x.hasLabel(
        'Token'
    ).has(
        'lemma',
        'love'
    ).as_(
        'love_01'
    )
).as_(
    'Not(love_mike_dobj)_01'
).select(
    'Not(love_mike_dobj)_01'
).outE().hasLabel(
    'dep_'
).has(
    'type',
    'nsubj'
).inV().hasLabel(
    'Token'
).has(
    'lemma',
    'mike'
).has(
    'dep',
    'nsubj'
).as_(
    'mike_01'
).select(
    'Not(love_mike_dobj)_01'
).outE().hasLabel(
    'dep_'
).has(
    'type',
    'dobj'
).inV().hasLabel(
    'Token'
).has(
    'dep',
    'dobj'
).as_(
    'dobj_01'
).select(
    'Not(love_mike_dobj)_01'
)
