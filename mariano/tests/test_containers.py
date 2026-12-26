from mariano import search
from mariano.examples.queries import choices, depth, exclusion, phrases
from mariano.labels import Pos, Take
from mariano.tests.tools import param_query
from mariano.tests.fixtures import *


@param_query
def test_results_not_union(request, func):
    union = search.Union(contents=[peter, jane, amanda, curry, mike])
    query = search.Not(item=union)
    func(query, request)


@param_query
def test_results_union(request, func):
    func(choices.participants(), request)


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
    func(choices.preferred_participant(), request)


@param_query
def test_alt_take_longest(request, func):
    func(choices.preferred_participant(Take.LONGEST), request)


@param_query
def test_alt_take_longest_head(request, func):
    alt = search.Alternative(contents=[peter, jane], take=Take.LONGEST_HEAD)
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
                               take=Take.LONGEST)

    func(query, request)


@param_query
def test_alt_first_with_syntactical_children(request, func):
    alt = search.Alternative(contents=[peter, jane], children=[thin],
                             take=Take.FIRST)
    query = search.Token(lemma='love', children=[alt])
    func(query, request)


@param_query
def test_not_with_syntactical_children(request, func):
    func(exclusion.excluding_love(), request)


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
    func(phrases.phrase_object(), request)


@param_query
def test_repeat_unlimited(request, func):
    func(depth.modified_descendants(), request)


@param_query
def test_repeat_x1(request, func):
    func(depth.modified_descendants(limit=1), request)


@param_query
def test_repeat_unlimited_take_last(request, func):
    query = search.Token(
        lemma='love',
        children=[
            search.Repeat(
                item=search.Token(), children=[search.Token(pos=Pos.ADJ)],
                limit = None,
                take=Take.LAST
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
                item=search.Token(), children=[search.Token(pos=Pos.ADJ)],
                limit = None,
                take=Take.LONGEST_HEAD
            )
        ]
    )
    func(query, request)

