import search

from tests.tools import compare_results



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

def test_results_not_union(request):
    union = search.Union(contents=[peter, jane, amanda, curry, mike])
    query = search.Not(contents=[union])
    compare_results(query, request)


def test_results_union(request):
    union = search.Union(contents=[peter, jane])
    query = search.Token(children=[union])
    compare_results(query, request)


def test_root_alt(request):
    query = search.Alternative(contents=[peter, jane])
    #from graph import g
    #vms=query.get_results_vms(g)
    #results=query.get_results(g)
    compare_results(query, request)


def test_root_union(request):
    query = search.Union(contents=[peter, jane])
    compare_results(query, request)


def test_results_alt(request):
    union = search.Alternative(contents=[peter, jane])
    query = search.Token(children=[union])
    compare_results(query, request)


def test_alt_take_longest(request):
    alt = search.Alternative(contents=[peter, jane], take=search.Alternative.LONGEST)
    query = search.Token(children=[alt])
    compare_results(query, request)


def test_results_alt_of_more_than_two(request):
    union = search.Alternative(contents=[amanda, mike, peter, football])
    query = search.Token(children=[union])
    compare_results(query, request)


def test_union_with_syntactical_children(request):
    query = search.Union(contents=[peter, jane], children=[thin])
    compare_results(query, request)


def test_union_with_union_syntactical_children(request):
    curry = search.Token(lemma='curry')
    union = search.Union(contents=[thin, hot])
    query = search.Union(contents=[curry, jane], children=[union])
    compare_results(query, request)

def test_alt_longest_with_syntactical_children(request):
    query = search.Alternative(contents=[peter, jane], children=[thin],
                               take=search.Alternative.LONGEST)

    compare_results(query, request)


def test_alt_first_with_syntactical_children(request):
    alt = search.Alternative(contents=[peter, jane], children=[thin],
                             take=search.Alternative.FIRST)
    query = search.Token(lemma='love', children=[alt])
    compare_results(query, request)


def test_not_with_syntactical_children(request):
    love = search.Token(lemma='love')
    dobj = search.Token(dep='dobj')
    query = search.Not(contents=[love], children=[mike, dobj])
    compare_results(query, request)


def test_results_nested_alt_union(request):
    union = search.Alternative(contents=[jane, search.Union(contents=[curry, football, peter])])
    query = search.Token(children=[union])
    compare_results(query, request)


def test_phrase_basic(request):
    query = search.Phrase(contents=[peter, loves, thin, jane])
    compare_results(query, request)


def test_phrase_in_token(request):
    thin_jane = search.Phrase(contents=[thin, jane], head=jane)
    query = search.Token(lemma='love', children=[peter, thin_jane])
    compare_results(query, request)


def test_repeat(request):
    query = search.Token(
        lemma='love',
        children=[
            search.Repeat(
                contents=[search.Token()], children=[search.Token(pos='ADJ')]
            )
        ]
    )

    compare_results(query, request)
