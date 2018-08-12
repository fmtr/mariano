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
def test_results_not_union(request, func):
    union = search.Union(contents=[peter, jane, amanda, curry, mike])
    query = search.Not(contents=[union])
    func(query, request)


@param_query
def test_results_union(request, func):
    union = search.Union(contents=[peter, jane])
    query = search.Token(children=[union])
    func(query, request)


@param_query
def test_root_alt(request, func):
    query = search.Alternative(contents=[peter, jane])
    func(query, request)


@param_query
def test_root_union(request, func):
    query = search.Union(contents=[peter, jane])
    func(query, request)


@param_query
def test_results_alt(request, func):
    union = search.Alternative(contents=[peter, jane])
    query = search.Token(children=[union])
    func(query, request)


@param_query
def test_alt_take_longest(request, func):
    alt = search.Alternative(contents=[peter, jane], take=search.Alternative.LONGEST)
    query = search.Token(children=[alt])
    func(query, request)

@param_query
def test_alt_take_longest_head(request, func):
    alt = search.Alternative(contents=[peter, jane], take=search.Alternative.LONGEST_HEAD)
    query = search.Token(lemma='love',children=[alt])
    func(query, request)


@param_query
def test_results_alt_of_more_than_two(request, func):
    union = search.Alternative(contents=[amanda, mike, peter, football])
    query = search.Token(children=[union])
    func(query, request)


@param_query
def test_union_with_syntactical_children(request, func):
    query = search.Union(contents=[peter, jane], children=[thin])
    func(query, request)


@param_query
def test_union_with_union_syntactical_children(request, func):
    curry = search.Token(lemma='curry')
    union = search.Union(contents=[thin, hot])
    query = search.Union(contents=[curry, jane], children=[union])
    func(query, request)


@param_query
def test_alt_longest_with_syntactical_children(request, func):
    query = search.Alternative(contents=[peter, jane], children=[thin],
                               take=search.Alternative.LONGEST)

    func(query, request)


@param_query
def test_alt_first_with_syntactical_children(request, func):
    alt = search.Alternative(contents=[peter, jane], children=[thin],
                             take=search.Alternative.FIRST)
    query = search.Token(lemma='love', children=[alt])
    func(query, request)


@param_query
def test_not_with_syntactical_children(request, func):
    love = search.Token(lemma='love')
    dobj = search.Token(dep='dobj')
    query = search.Not(contents=[love], children=[mike, dobj])
    func(query, request)


@param_query
def test_results_nested_alt_union(request, func):
    union = search.Alternative(contents=[jane, search.Union(contents=[curry, football, peter])])
    query = search.Token(children=[union])
    func(query, request)


@param_query
def test_phrase_basic(request, func):
    query = search.Phrase(contents=[peter, loves, thin, jane])
    func(query, request)


@param_query
def test_phrase_in_token(request, func):
    thin_jane = search.Phrase(contents=[thin, jane], head=jane)
    query = search.Token(lemma='love', children=[peter, thin_jane])
    func(query, request)


@param_query
def test_repeat_unlimited(request, func):
    query = search.Token(
        lemma='love',
        children=[
            search.Repeat(
                item=search.Token(), children=[search.Token(pos='ADJ')],
                limit = None,
            )
        ]
    )
    func(query, request)


@param_query
def test_repeat_x1(request, func):
    query = search.Token(
        lemma='love',
        children=[
            search.Repeat(
                item=search.Token(), children=[search.Token(pos='ADJ')],
                limit = 1,
            )
        ]
    )
    func(query, request)


@param_query
def test_repeat_unlimited_take_last(request, func):
    query = search.Token(
        lemma='love',
        children=[
            search.Repeat(
                item=search.Token(), children=[search.Token(pos='ADJ')],
                limit = None,
                take=search.Repeat.LAST
            )
        ]
    )
    func(query, request)

@param_query
def test_repeat_unlimited_take_longest(request, func):
    query = search.Token(
        lemma='love',
        children=[
            search.Repeat(
                item=search.Token(), children=[search.Token(pos='ADJ')],
                limit = None,
                take=search.Repeat.LONGEST_HEAD
            )
        ]
    )
    func(query, request)
