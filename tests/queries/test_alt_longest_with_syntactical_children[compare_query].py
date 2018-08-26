
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().as_(
    'Alternative(peter_jane_thin)_01'
).optional(
    x.has(
        'lemma',
        'peter'
    ).has(
        'dep',
        'nsubj'
    ).as_(
        'peter_01'
    ).as_(
        'Alternative(peter_jane_thin)_01_opt'
    )
).select(
    'Alternative(peter_jane_thin)_01'
).optional(
    x.has(
        'lemma',
        'jane'
    ).has(
        'dep',
        'dobj'
    ).as_(
        'jane_01'
    ).as_(
        'Alternative(peter_jane_thin)_01_opt'
    )
).select(
    'Alternative(peter_jane_thin)_01'
).select(
    Pop.all_,
    'Alternative(peter_jane_thin)_01_opt'
).order(
    Scope.local
).by(
    'text_phrase_len',
    Order.decr
).limit(
    Scope.local,
    1
).as_(
    'Alternative(peter_jane_thin)_01'
).outE().hasLabel(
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
).select(
    'Alternative(peter_jane_thin)_01'
)
