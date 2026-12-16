from mariano.tests.tools import param_query
from mariano.tests.fixtures import *


@param_query
def test_tokens_specific_01(request, func):
    func(peter, request)


@param_query
def test_tokens_specific_02(request, func):
    func(jane, request)


@param_query
def test_tokens_specific_03(request, func):
    query = search.Token(lemma='love')
    func(query, request)


@param_query
def test_token_single_lemma_text(request, func):
    query = search.Token(lemma='love', text='loved')
    func(query, request)


@param_query
def test_token_single_lemma_tag(request, func):
    query = search.Token(lemma='love', tag='VBZ')
    func(query, request)


@param_query
def test_token_single_lemma_pos(request, func):
    query = search.Token(pos='VERB')
    func(query, request)


@param_query
def test_token_single_lemma_dep(request, func):
    query = search.Token(dep='amod')
    func(query, request)


@param_query
def test_token_dep_parent_pos_child(request, func):
    amod_parent = search.Token(children=[search.Token(dep='amod')])
    query = search.Token(pos='VERB', children=[amod_parent])
    func(query, request)


@param_query
def test_token_pos_propn(request, func):
    query = search.Token(pos=['PROPN'])
    func(query, request)


@param_query
def test_token_all_properties_unions(request, func):
    query = search.Token(
        lemma=['peter', 'jane'], dep=['nsubj', 'dobj'], text=['Peter', 'Jane'],
        pos=['NOUN', 'PROPN'], tag=['NNP', 'NNP']
    )
    func(query, request)


@param_query
def test_token_tense_past(request, func):
    query = search.Token(tense='past')
    func(query, request)


@param_query
def test_token_negated(request, func):
    query = search.Token(negated=True)
    func(query, request)
