from tests.fixtures import *
from graph import nlp, setup_graph
import pytest

g = setup_graph()

sentences = """
Steve loved Amanda until Wednesday.
Paul and Mike had a beer one cold February.
Graham thought that Jennifer liked gardening, but she hated it.
""".strip().splitlines()


def to_graph(sentence):
    token = search.Token.from_text(sentence, nlp=nlp)
    token.to_graph(g)
    return token


def remove_from_graph(token):
    vertices = [t.vertex for t in token.subtree]
    g.V(*vertices).drop().toList()


@pytest.mark.parametrize('sentence', sentences)
def test_to_from_dict_vertex(sentence):
    token = to_graph(sentence)
    as_dict = token.to_dict()
    token_from_dict = search.Token.from_dict(as_dict)
    token_from_vertex = search.Token.from_vertex(token.vertex, g)
    remove_from_graph(token)

    assert token == token_from_dict
    assert token == token_from_vertex
