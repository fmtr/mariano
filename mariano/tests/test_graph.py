from mariano.graph import setup_graph


def test_graph_contains_document_and_sentence_roots():
    g = setup_graph()
    documents = g.V().has_label('Document')
    assert documents.count().next() == 1
    roots = g.V().has_label('Document').out('sentence').out('root')
    assert roots.has_label('Token').has('dep', 'ROOT').count().next() == 8
