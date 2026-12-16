from gremlin_python.process.graph_traversal import __ as x

from mariano.labels import Edge, Label
from mariano.search import ElementQuery


def annotate(g, name: str, pattern: ElementQuery):
    """

    Link distinct matching heads to one concept. Annotations accumulate;
    narrowing the pattern later does not retract previous matches.

    """
    concepts = g.V().has_label(Label.CONCEPT.value).has('name', name)
    create = x.add_v(Label.CONCEPT.value).property('name', name)
    concept = concepts.fold().coalesce(x.unfold(), create).next()
    matches = pattern.get_query(g).dedup()
    linked = x.out(Edge.DENOTES.value).has_id(concept.id)
    matches.not_(linked).add_e(Edge.DENOTES.value).to(concept).iterate()
    return concept
