import search

from tests.tools import param_query

loves = search.Token(lemma='love')
peter = search.Token(lemma='peter', dep='nsubj')
mike = search.Token(lemma='mike', dep='nsubj')
jane = search.Token(lemma='jane', dep='dobj')
thin = search.Token(lemma='thin', dep='amod')
amanda = search.Token(lemma='amanda', dep='dobj')
football = search.Token(lemma='football', dep='dobj')
hot = search.Token(lemma='hot', dep='amod')
curry = search.Token(lemma='curry', dep='dobj', lefts=[hot])
dancing = search.Token(lemma='dancing', dep='dobj')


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
def test_token_single_lemma_orth(request, func):
    query = search.Token(lemma='love', orth='loved')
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
    amod_parent = search.Token(lefts=[search.Token(dep='amod')])
    query = search.Token(pos='VERB', rights=[amod_parent])
    func(query, request)

@param_query
def test_token_pos_propn(request, func):
    query = search.Token(pos=['PROPN'])
    func(query, request)

@param_query
def test_token_all_properties_unions(request, func):
    query = search.Token(
        lemma=['peter', 'jane'], dep=['nsubj', 'dobj'], orth=['Peter', 'Jane'],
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