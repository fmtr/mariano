from mariano import search
from mariano.tests.tools import param_query
from mariano.tests.fixtures import *


@param_query
def test_document_basic(request, func):
    query = search.Document()
    func(query, request)


@param_query
def test_document_sentence_basic(request, func):
    query = search.Document(sentences=[search.Sentence(root=loves)])
    func(query, request)


@param_query
def test_document_sentence_complex(request, func):
    loves = search.Token(lemma='love', children=[search.Token(lemma='jane')])
    query = search.Document(sentences=[search.Sentence(root=loves)])
    func(query, request)


@param_query
def test_document_sentence_union(request, func):
    loves = search.Token(lemma='love', children=[search.Token(lemma='jane')])
    hates = search.Token(lemma='hate')
    query = search.Document(
        sentences=[
            search.Union(
                contents=[
                    search.Sentence(root=loves),
                    search.Sentence(root=hates),
                ]
            )
        ]

    )
    func(query, request)


@param_query
def test_document_union(request, func):
    loves = search.Token(lemma='love', children=[search.Token(lemma='jane')])
    hates = search.Token(lemma='hate')
    docs = [
        search.Document(sentences=[search.Sentence(root=token)])
        for token in (loves, hates)
    ]
    query = search.Union(contents=docs)
    func(query, request)
