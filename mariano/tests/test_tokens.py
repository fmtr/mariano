from mariano.labels import Dep, Pos, Tag, Tense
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
    query = search.Token(lemma='love', tag=Tag.VBZ)
    func(query, request)


@param_query
def test_token_single_lemma_pos(request, func):
    query = search.Token(pos=Pos.VERB)
    func(query, request)


@param_query
def test_token_single_lemma_dep(request, func):
    query = search.Token(dep=Dep.AMOD)
    func(query, request)


@param_query
def test_token_dep_parent_pos_child(request, func):
    amod_parent = search.Token(children=[search.Token(dep=Dep.AMOD)])
    query = search.Token(pos=Pos.VERB, children=[amod_parent])
    func(query, request)


@param_query
def test_token_pos_propn(request, func):
    query = search.Token(pos=[Pos.PROPN])
    func(query, request)


@param_query
def test_token_all_properties_unions(request, func):
    query = search.Token(
        lemma=['peter', 'jane'], dep=[Dep.NSUBJ, Dep.DOBJ], text=['Peter', 'Jane'],
        pos=[Pos.NOUN, Pos.PROPN], tag=[Tag.NNP, Tag.NNP]
    )
    func(query, request)


@param_query
def test_token_tense_past(request, func):
    query = search.Token(tense=Tense.PAST)
    func(query, request)


@param_query
def test_token_negated(request, func):
    query = search.Token(negated=True)
    func(query, request)
