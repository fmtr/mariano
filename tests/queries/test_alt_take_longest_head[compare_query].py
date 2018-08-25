
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'lemma',
    'love'
).as_(
    'love_01'
).as_(
    'Alternative(peter_jane)_01'
).optional(
    x.outE().hasLabel(
        'dep'
    ).has(
        'type',
        'nsubj'
    ).inV().has(
        'lemma',
        'peter'
    ).has(
        'dep',
        'nsubj'
    ).as_(
        'peter_01'
    ).as_(
        'Alternative(peter_jane)_01_opt'
    )
).select(
    'Alternative(peter_jane)_01'
).optional(
    x.outE().hasLabel(
        'dep'
    ).has(
        'type',
        'dobj'
    ).inV().has(
        'lemma',
        'jane'
    ).has(
        'dep',
        'dobj'
    ).as_(
        'jane_01'
    ).as_(
        'Alternative(peter_jane)_01_opt'
    )
).select(
    'Alternative(peter_jane)_01'
).select(
    Pop.all_,
    'Alternative(peter_jane)_01_opt'
).order(
    Scope.local
).by(
    'orth_len',
    Order.decr
).limit(
    Scope.local,
    1
).as_(
    'Alternative(peter_jane)_01'
).select(
    'love_01'
)
