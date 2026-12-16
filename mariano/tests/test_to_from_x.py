import pytest

from mariano import search
from mariano.graph import nlp
from mariano.tests import tools

sentences = """
Steve loved Amanda until Wednesday.
Paul and Mike had a beer one cold February.
Graham thought that Jennifer liked gardening, but she hated it.
""".strip().splitlines()


@pytest.mark.parametrize('sentence', sentences)
def test_to_from_dict_vertex(sentence, graph):
    token = search.Token.from_text(sentence, nlp=nlp)
    token.to_graph(graph)
    token_from_dict = search.Token.from_dict(token.to_dict())
    token_from_vertex = search.Token.from_vertex(token.vertex, graph, recurse=True)
    vertices = [t.vertex for t in token.subtree]
    graph.V(*vertices).drop().iterate()

    assert token == token_from_dict
    tools.compare_dicts(token.to_dict(), token_from_vertex.to_dict())
