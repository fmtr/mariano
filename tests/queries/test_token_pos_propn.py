
from graph import g
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order

g.V().has(
    'pos',
    'PROPN'
).as_(
    "['PROPN']_01"
).choose(
    x.select(
        "['PROPN']_01"
    ),
    x.select(
        "['PROPN']_01"
    ),
    x.constant(
        []
    ).as_(
        "['PROPN']_01"
    )
).select(
    "['PROPN']_01"
)
