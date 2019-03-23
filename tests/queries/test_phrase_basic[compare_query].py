
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().hasLabel(
    'Token'
).has(
    'lemma',
    'peter'
).has(
    'dep',
    'nsubj'
).as_(
    'peter_01'
).outE().hasLabel(
    'seq'
).inV().hasLabel(
    'Token'
).has(
    'lemma',
    'love'
).as_(
    'love_01'
).outE().hasLabel(
    'seq'
).inV().has(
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
).outE().hasLabel(
    'seq'
).inV().has(
    'dep_',
    'dobj'
).hasLabel(
    'Token'
).has(
    'lemma',
    'jane'
).has(
    'dep',
    'dobj'
).as_(
    'jane_01'
).select(
    'peter_01'
).as_(
    'Phrase(peter_love_thin_jane)_01'
)
