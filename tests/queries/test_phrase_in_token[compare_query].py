
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Token'
).has(
    'lemma',
    'love'
).as_(
    'love_01'
).outE().hasLabel(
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
).select(
    'love_01'
).outE().hasLabel(
    'dep_'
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
).inE().hasLabel(
    'seq'
).outV().has(
    'dep_',
    'amod'
).hasLabel(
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
    'jane_01'
).as_(
    'Phrase(thin_jane)_01'
).select(
    'love_01'
)
