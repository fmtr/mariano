
from mariano.graph import setup_graph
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
).repeat(
    x.outE().hasLabel(
        'dep_'
    ).inV().hasLabel(
        'Token'
    ).as_(
        '*Token*_01'
    ).as_(
        'Repeat(*Token*_ADJ)_01_opt'
    )
).emit().as_(
    'Repeat(*Token*_ADJ)_01'
).select(
    Pop.all_,
    'Repeat(*Token*_ADJ)_01_opt'
).order(
    Scope.local
).by(
    'text_len',
    Order.desc
).limit(
    Scope.local,
    1
).as_(
    '*Token*_01'
).select(
    'Repeat(*Token*_ADJ)_01'
).outE().hasLabel(
    'dep_'
).inV().hasLabel(
    'Token'
).has(
    'pos',
    'ADJ'
).as_(
    'ADJ_01'
).select(
    'Repeat(*Token*_ADJ)_01'
).select(
    'love_01'
)
