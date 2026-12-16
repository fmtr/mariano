from mariano.labels import Dep, Edge, Label


def test_graph_contains_document_and_sentence_roots(graph):
    documents = graph.V().has_label(Label.DOCUMENT.value)
    assert documents.count().next() == 1
    roots = graph.V().has_label(Label.DOCUMENT.value).out(Edge.SENTENCE.value).out(Edge.ROOT.value)
    assert roots.has_label(Label.TOKEN.value).has('dep', Dep.ROOT.value).count().next() == 8
