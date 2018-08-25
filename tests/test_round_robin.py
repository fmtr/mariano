from tests.fixtures import *
from graph import nlp, setup_graph

g = setup_graph()

def test_equality():
    test_sentence = search.Token.from_text("Steve loved Amanda until Wednesday.", nlp=nlp)
    vertex = test_sentence.to_graph(g)
    d=test_sentence.to_dict()
    test_from_dict=search.Token.from_dict(d)

    vertices=[c.vertex for c in test_sentence.subtree]
    g.V(*vertices).drop().toList()
    #for c in test_sentence.subtree:
    #    g.V(c.vertex).drop()
    assert test_sentence==test_from_dict
    #g.V(vertex).drop().toList()



