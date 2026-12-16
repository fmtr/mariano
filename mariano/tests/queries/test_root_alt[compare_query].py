
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().as_(
    'Alternative(peter_jane)_01'
).optional(
    x.hasLabel(
        'Token'
    ).has(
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
    x.hasLabel(
        'Token'
    ).has(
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
    Pop.first,
    'Alternative(peter_jane)_01_opt'
).as_(
    'Alternative(peter_jane)_01'
)
