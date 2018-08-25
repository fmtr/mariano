from tests.fixtures import *
from graph import nlp, setup_graph
import pytest

g = setup_graph()

sentences = """
Steve loved Amanda until Wednesday.
""".strip().splitlines()


def to_graph(sentence):
    token = search.Token.from_text(sentence, nlp=nlp)
    token.to_graph(g)
    return token

def remove_from_graph(token):
    vertices=[t.vertex for t in token.subtree]
    g.V(*vertices).drop().toList()


@pytest.mark.parametrize('test_sentence', sentences)
def test_equality(test_sentence):
    test_sentence=to_graph(test_sentence)
    # test_sentence = search.Token.from_text("Steve loved Amanda until Wednesday.", nlp=nlp)
    # vertex = test_sentence.to_graph(g)
    # test_sentence=sentences[0]
    d = test_sentence.to_dict()
    test_from_dict = search.Token.from_dict(d)

    # for c in test_sentence.subtree:
    #    g.V(c.vertex).drop()
    assert test_sentence == test_from_dict

    test_from_vertex = search.Token.from_vertex(test_sentence.vertex, g)

    # test_sentence.children=[]
    eq = test_sentence.to_dict() == test_from_dict.to_dict()
    for k in test_sentence.to_dict().keys() | test_from_vertex.to_dict().keys():
        print(k, test_sentence.to_dict()[k], test_from_vertex.to_dict()[k])
    assert test_sentence == test_from_vertex
    remove_from_graph(test_sentence)
