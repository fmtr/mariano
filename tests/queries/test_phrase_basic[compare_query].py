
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
).outE().hasLabel(
    'seq'
).inV().has(
    'lemma',
    'love'
).as_(
    'love_01'
).outE().hasLabel(
    'seq'
).inV().has(
    'dep',
    'amod'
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
    'dep',
    'dobj'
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
