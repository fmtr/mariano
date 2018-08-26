import search

from tests.tools import param_query
from tests.fixtures import *


@param_query
def test_sentence_basic(request, func):
    query = search.Sentence()
    func(query, request)

@param_query
def test_sentence_root_basic(request, func):
    query = search.Sentence(root=loves)
    func(query, request)

@param_query
def test_sentence_root_complex(request, func):
    loves=search.Token(lemma='love',children=[search.Token(lemma='jane')])
    query = search.Sentence(root=loves)
    func(query, request)
