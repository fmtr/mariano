def test_graph_contains_document_and_sentence_roots(graph):
    g = graph
    documents = g.V().has_label('Document')
    assert documents.count().next() == 1
    roots = g.V().has_label('Document').out('sentence').out('root')
    assert roots.has_label('Token').has('dep', 'ROOT').count().next() == 8
