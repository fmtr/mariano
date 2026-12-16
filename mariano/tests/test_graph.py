from mariano.graph import setup_graph


def test_graph_contains_document_and_sentence_roots():
    g = setup_graph()
    documents = g.V().hasLabel('Document')
    assert documents.count().next() == 1
    roots = g.V().hasLabel('Document').out('sentence').out('root')
    assert roots.hasLabel('Token').has('dep', 'ROOT').count().next() == 8
