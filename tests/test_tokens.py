import search

from tests.tools import check_results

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


def compare_results(e, a):
    for result in a:
        assert result in e

    for result in e:
        assert result in a

    assert len(e) == len(a)


def test_tokens_specific_01(request):
    check_results(peter, request)


def test_tokens_specific_02(request):
    check_results(jane, request)


def test_tokens_specific_03(request):
    query = search.Token(lemma='love')
    check_results(query, request)


def test_token_single_lemma_orth(request):
    query = search.Token(lemma='love', orth='loved')
    check_results(query, request)


def test_token_single_lemma_tag(request):
    query = search.Token(lemma='love', tag='VBZ')
    check_results(query, request)


def test_token_single_lemma_pos(request):
    query = search.Token(pos='VERB')
    check_results(query, request)


def test_token_single_lemma_dep(request):
    query = search.Token(dep='amod')
    check_results(query, request)


def test_token_dep_parent_pos_child(request):
    amod_parent = search.Token(lefts=[search.Token(dep='amod')])
    query = search.Token(pos='VERB', rights=[amod_parent])
    check_results(query, request)


def test_token_pos_propn(request):
    query = search.Token(pos=['PROPN'])
    check_results(query, request)


def test_token_all_properties_unions(request):
    query = search.Token(
        lemma=['peter', 'jane'], dep=['nsubj', 'dobj'], orth=['Peter', 'Jane'],
        pos=['NOUN', 'PROPN'], tag=['NNP', 'NNP']
    )
    check_results(query, request)