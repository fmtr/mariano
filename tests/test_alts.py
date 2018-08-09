from graph import g, nlp
import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T
import textwrap
from tools import to_python
from itertools import zip_longest

import search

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


def test_tokens_basic():
    query = peter

    expected = ['Peter', 'Peter', 'Peter']
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    query = jane
    expected = ['Jane']
    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_tokens_specific():
    query = search.Token(lemma='love')
    expected = ['loves', 'loves', 'loved', 'loves']
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    query = search.Token(lemma='love', orth='loved')
    expected = ['loved']
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    query = search.Token(lemma='love', tag='VBZ')
    expected = ['loves', 'loves', 'loves']
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    query = search.Token(pos='VERB')
    expected = ['loves', 'hates', 'avoids', 'loved', 'loves', 'loves']
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    query = search.Token(dep='amod')
    expected = ['thin', 'hot']
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    amod_parent = search.Token(lefts=[search.Token(dep='amod')])
    query = search.Token(pos='VERB', rights=[amod_parent])

    expected = [{'*Token*': 'Jane', 'VERB': 'loves', 'amod': 'thin'},
                {'*Token*': 'curry', 'VERB': 'loves', 'amod': 'hot'}]
    actual = query.get_results_test(g)
    compare_results(expected, actual)

    query = search.Token(
        lemma={'peter', 'jane'}, dep={'nsubj', 'dobj'}, orth={'Peter', 'Jane'},
        pos={'NOUN', 'PROPN'}, tag=['NNP', 'NNP']
    )
    # query.print(g)
    expected = ['Peter', 'Peter', 'Jane', 'Peter']
    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_results_not_union():
    union = search.Union(contents=[peter, jane, amanda, curry, mike])
    query = search.Not(contents=[union])

    expected = [
        {'Not(peter_jane_amanda_curry_mike)': 'London'},
        {'Not(peter_jane_amanda_curry_mike)': 'football'},
        {'Not(peter_jane_amanda_curry_mike)': '.'},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': '.'},
        {'Not(peter_jane_amanda_curry_mike)': 'hates'},
        {'Not(peter_jane_amanda_curry_mike)': '.'},
        {'Not(peter_jane_amanda_curry_mike)': '.'},
        {'Not(peter_jane_amanda_curry_mike)': 'thin'},
        {'Not(peter_jane_amanda_curry_mike)': 'Phil'},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': 'avoids'},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': 'loved'},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': '.'},
        {'Not(peter_jane_amanda_curry_mike)': 'loves'},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': 'hot'},
        {'Not(peter_jane_amanda_curry_mike)': 'loves'},
        {'Not(peter_jane_amanda_curry_mike)': 'London'},
        {'Not(peter_jane_amanda_curry_mike)': '.'},
        {'Not(peter_jane_amanda_curry_mike)': None},
        {'Not(peter_jane_amanda_curry_mike)': 'grim'},
        {'Not(peter_jane_amanda_curry_mike)': 'loves'}
    ]

    actual = query.get_results_test(g)
    keys = set(actual[0].keys()) - {'Not(peter_jane_amanda_curry_mike)'}
    for a in actual:
        for k in keys:
            a.pop(k)
    compare_results(expected, actual)


def test_results_union():
    union = search.Union(contents=[peter, jane])
    query = search.Token(children=[union])

    expected = [{'peter_jane': 'Peter', 'peter': 'Peter', 'jane': ''},
                {'peter_jane': 'Peter', 'peter': 'Peter', 'jane': ''},
                {'peter_jane': 'Peter', 'peter': 'Peter', 'jane': ''},
                {'peter_jane': 'Jane', 'peter': '', 'jane': 'Jane'}]

    actual = query.get_results_test(g)

    for a in actual:
        a.pop('*Token*')

    compare_results(expected, actual)


def test_root_alt():
    query = search.Alternative(contents=[peter, jane])
    query.print(g)

    expected = [{'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': 'Jane', 'peter': '', 'peter_jane': 'Jane'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_root_union():
    query = search.Union(contents=[peter, jane])
    expected = [{'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': 'Jane', 'peter': '', 'peter_jane': 'Jane'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_results_alt():
    union = search.Alternative(contents=[peter, jane])
    query = search.Token(children=[union])
    query.print(g)

    expected = [{'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': 'Jane', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'}]

    actual = query.get_results_test(g)
    for a in actual:
        a.pop('*Token*')

    compare_results(expected, actual)


def test_alt_take_longest():
    alt = search.Alternative(contents=[peter, jane], take=search.Alternative.LONGEST)
    query = search.Token(children=[alt])
    query.print(g)

    expected = [{'peter_jane': 'Peter', 'peter': 'Peter', 'jane': ''},
                {'peter_jane': 'Peter', 'peter': 'Peter', 'jane': ''},
                {'peter_jane': 'Jane', 'peter': 'Peter', 'jane': 'Jane'}]

    actual = query.get_results_test(g)
    for a in actual:
        a.pop('*Token*')
    print(actual)
    compare_results(expected, actual)


def test_results_alt_of_more_than_two():
    union = search.Alternative(contents=[amanda, mike, peter, football])
    query = search.Token(children=[union])

    expected = [{
        'amanda_mike_peter_football': 'Peter', 'amanda': '', 'mike': '', 'peter': 'Peter',
        'football': 'football'
    }, {
        'amanda_mike_peter_football': 'Peter', 'amanda': '', 'mike': '', 'peter': 'Peter',
        'football': ''
    }, {
        'amanda_mike_peter_football': 'Mike', 'amanda': '', 'mike': 'Mike', 'peter': '',
        'football': ''
    }, {
        'amanda_mike_peter_football': 'Amanda', 'amanda': 'Amanda', 'mike': 'Mike', 'peter': '',
        'football': ''
    }, {
        'amanda_mike_peter_football': 'Peter', 'amanda': '', 'mike': '', 'peter': 'Peter',
        'football': ''
    }]

    actual = query.get_results_test(g)
    for a in actual:
        a.pop('*Token*')

    print(actual)

    compare_results(expected, actual)


def test_union_with_syntactical_children():
    query = search.Union(contents=[peter, jane], children=[thin])

    expected = [{'jane': 'Jane', 'peter': '', 'peter_jane_thin': 'Jane', 'thin': 'thin'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_union_with_union_syntactical_children():
    curry = search.Token(lemma='curry')
    union = search.Union(contents=[thin, hot])
    query = search.Union(contents=[curry, jane], children=[union])

    expected = [
        {
            'curry_jane_thin_hot': 'Jane', 'curry': '', 'jane': 'Jane', 'thin_hot': 'thin',
            'thin': 'thin', 'hot': ''
        }, {
            'curry_jane_thin_hot': 'curry', 'curry': 'curry', 'jane': '', 'thin_hot': 'hot',
            'thin': '', 'hot': 'hot'
        }
    ]

    actual = query.get_results_test(g)
    # print(actual)
    compare_results(expected, actual)


def test_alt_longest_with_syntactical_children():
    query = search.Alternative(contents=[peter, jane], children=[thin],
                               take=search.Alternative.LONGEST)

    expected = [{'jane': 'Jane', 'peter': '', 'peter_jane_thin': 'Jane', 'thin': 'thin'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_alt_first_with_syntactical_children():
    alt = search.Alternative(contents=[peter, jane], children=[thin],
                             take=search.Alternative.FIRST)
    query = search.Token(lemma='love', children=[alt])
    query.print(g)

    expected = []

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_not_with_syntactical_children():
    love = search.Token(lemma='love')
    dobj = search.Token(dep='dobj')
    query = search.Not(contents=[love], children=[mike, dobj])
    query.print(g)

    expected = [{'Not(love_mike_dobj)': 'avoids', 'dobj': 'London', 'love': '', 'mike': 'Mike'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_results_nested_alt_union():
    union = search.Alternative(contents=[jane, search.Union(contents=[curry, football, peter])])
    query = search.Token(children=[union])

    exprected = [
        {
            'jane_curry_football_peter': 'football', 'jane': '',
            'curry_football_peter': 'football', 'curry': '', 'hot': '',
            'football': 'football', 'peter': ''
        },
        {
            'jane_curry_football_peter': 'Peter', 'jane': '',
            'curry_football_peter': 'Peter', 'curry': '', 'hot': '', 'football': '',
            'peter': 'Peter'
        },
        {
            'jane_curry_football_peter': 'Jane', 'jane': 'Jane',
            'curry_football_peter': 'Peter', 'curry': '', 'hot': '', 'football': '',
            'peter': 'Peter'
        },
        {
            'jane_curry_football_peter': 'curry', 'jane': '',
            'curry_football_peter': 'curry', 'curry': 'curry', 'hot': 'hot', 'football': '',
            'peter': ''
        },
        {
            'jane_curry_football_peter': 'Peter', 'jane': '',
            'curry_football_peter': 'Peter', 'curry': '', 'hot': '', 'football': '',
            'peter': 'Peter'
        }
    ]

    actual = query.get_results_test(g)
    for a in actual:
        a.pop('*Token*')

    compare_results(exprected, actual)


def test_phrase_basic():
    query = search.Phrase(contents=[peter, loves, thin, jane])
    # query.print(g)

    expected = [
        {
            'jane': 'Jane', 'love': 'loves', 'peter': 'Peter',
            'peter_love_thin_jane': 'Peter', 'thin': 'thin'
        }
    ]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_phrase_in_token():
    thin_jane = search.Phrase(contents=[thin, jane], head=jane)
    query = search.Token(lemma='love', children=[peter, thin_jane])
    query.print(g)

    expected = [
        {'love': 'loves', 'peter': 'Peter', 'thin_jane': 'Jane', 'thin': 'thin', 'jane': 'Jane'}]

    actual = query.get_results_test(g)
    # print(actual)
    compare_results(expected, actual)
