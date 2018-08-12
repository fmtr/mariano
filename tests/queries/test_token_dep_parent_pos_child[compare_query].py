
from graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

g.V().has(
    'pos',
    'VERB'
).as_(
    'VERB_01'
).out(
    'dep'
).as_(
    '*Token*_01'
).out(
    'dep'
).has(
    'dep',
    'amod'
).as_(
    'amod_01'
).select(
    '*Token*_01'
).select(
    'VERB_01'
).choose(
    x.select(
        'VERB_01'
    ),
    x.select(
        'VERB_01'
    ),
    x.constant(
        []
    ).as_(
        'VERB_01'
    )
).choose(
    x.select(
        '*Token*_01'
    ),
    x.select(
        '*Token*_01'
    ),
    x.constant(
        []
    ).as_(
        '*Token*_01'
    )
).choose(
    x.select(
        'amod_01'
    ),
    x.select(
        'amod_01'
    ),
    x.constant(
        []
    ).as_(
        'amod_01'
    )
).select(
    'VERB_01',
    '*Token*_01',
    'amod_01'
)
