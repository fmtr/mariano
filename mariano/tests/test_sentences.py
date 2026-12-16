from mariano import search
from mariano.tests.tools import param_query
from mariano.tests.fixtures import *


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

@param_query
def test_sentence_root_union(request, func):
    loves = search.Token(lemma='love', children=[search.Token(lemma='jane')])
    hates = search.Token(lemma='hate')
    query = search.Sentence(root=search.Union(contents=[loves,hates]))
    func(query, request)
