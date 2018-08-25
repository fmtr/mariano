from tests.fixtures import *
from graph import nlp, setup_graph

g = setup_graph()

def test_equality():
    test_sentence = search.Token.from_text("Steve loved Amanda until Wednesday.", nlp=nlp)
    vertex = test_sentence.to_graph(g)
    d=test_sentence.to_dict()
    test_from_dict=search.Token.from_dict(d)


    #for c in test_sentence.subtree:
    #    g.V(c.vertex).drop()
    assert test_sentence==test_from_dict

    test_from_vertex=search.Token.from_vertex(vertex,g)

    #test_sentence.children=[]
    eq=test_sentence.to_dict() == test_from_dict.to_dict()
    for k in test_sentence.to_dict().keys()|test_from_vertex.to_dict().keys():
        print(k,test_sentence.to_dict()[k],test_from_vertex.to_dict()[k])
    assert test_sentence==test_from_vertex
    vertices = [c.vertex for c in test_sentence.subtree]
    g.V(*vertices).drop().toList()



