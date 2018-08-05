import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T
import textwrap
from tools import to_python
from itertools import zip_longest

import search

# load_statics(globals())
nlp = spacy.load('en_core_web_sm')

# I hope that a study of very long sentences will arm you with strategies that are almost as diverse as the sentences themselves, such as: starting each clause with the same word, tilting with dependent clauses toward a revelation at the end, padding with parentheticals, showing great latitude toward standard punctuation, rabbit-trailing away from the initial subject, encapsulating an entire life, and lastly, as this sentence is, celebrating the list.
# Safaa Boular, 18, of Vauxhall, London, was convicted of preparing terrorism acts at home after failing to travel to Syria to join Islamic State militants.
document = """
Mike loved Amanda.
Peter loves football.
Peter loves thin Jane.
Peter loves hot curry.
Phil hates grim London.
""".strip().splitlines()
document = ' '.join(document)

graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()
doc = nlp(document)
search.Document.from_spacy(doc).to_graph(g)

peter = search.Token(lemma='peter', dep='nsubj')
mike = search.Token(lemma='mike', dep='nsubj')
jane = search.Token(lemma='jane', dep='dobj')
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

    query.print(g)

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
    expected = ['loves', 'loves', 'hates', 'loved', 'loves']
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


def test_results_not_token():
    query = search.Not(children=[peter])

    expected = [
        {'Not(peter)': '.', 'peter': ''}, {'Not(peter)': 'Mike', 'peter': ''},
        {'Not(peter)': None, 'peter': ''}, {'Not(peter)': 'Amanda', 'peter': ''},
        {'Not(peter)': 'hates', 'peter': ''}, {'Not(peter)': 'Phil', 'peter': ''},
        {'Not(peter)': '.', 'peter': ''}, {'Not(peter)': 'London', 'peter': ''},
        {'Not(peter)': None, 'peter': ''}, {'Not(peter)': 'loves', 'peter': ''},
        {'Not(peter)': 'grim', 'peter': ''}, {'Not(peter)': '.', 'peter': ''},
        {'Not(peter)': 'football', 'peter': ''}, {'Not(peter)': '.', 'peter': ''},
        {'Not(peter)': None, 'peter': ''}, {'Not(peter)': 'loves', 'peter': ''},
        {'Not(peter)': 'Jane', 'peter': ''}, {'Not(peter)': 'thin', 'peter': ''},
        {'Not(peter)': '.', 'peter': ''}, {'Not(peter)': 'loves', 'peter': ''},
        {'Not(peter)': None, 'peter': ''}, {'Not(peter)': 'curry', 'peter': ''},
        {'Not(peter)': 'hot', 'peter': ''}, {'Not(peter)': None, 'peter': ''},
        {'Not(peter)': 'loved', 'peter': ''}, {'Not(peter)': None, 'peter': ''}
    ]

    actual = query.get_results_test(g)
    print(actual)
    compare_results(expected, actual)


def test_results_not_union():
    union = search.Union(children=[peter, jane, amanda, curry])
    query = search.Not(children=[union])

    expected = [{'Not(peter_jane_amanda_curry)': 'thin'}, {'Not(peter_jane_amanda_curry)': '.'},
                {'Not(peter_jane_amanda_curry)': 'loves'}, {'Not(peter_jane_amanda_curry)': None},
                {'Not(peter_jane_amanda_curry)': 'hot'}, {'Not(peter_jane_amanda_curry)': None},
                {'Not(peter_jane_amanda_curry)': 'loved'}, {'Not(peter_jane_amanda_curry)': None},
                {'Not(peter_jane_amanda_curry)': '.'}, {'Not(peter_jane_amanda_curry)': 'Mike'},
                {'Not(peter_jane_amanda_curry)': None}, {'Not(peter_jane_amanda_curry)': 'hates'},
                {'Not(peter_jane_amanda_curry)': 'Phil'}, {'Not(peter_jane_amanda_curry)': '.'},
                {'Not(peter_jane_amanda_curry)': 'London'}, {'Not(peter_jane_amanda_curry)': None},
                {'Not(peter_jane_amanda_curry)': 'loves'}, {'Not(peter_jane_amanda_curry)': 'grim'},
                {'Not(peter_jane_amanda_curry)': '.'}, {'Not(peter_jane_amanda_curry)': 'football'},
                {'Not(peter_jane_amanda_curry)': '.'}, {'Not(peter_jane_amanda_curry)': None},
                {'Not(peter_jane_amanda_curry)': 'loves'}]

    actual = query.get_results_test(g)
    keys = set(actual[0].keys()) - {'Not(peter_jane_amanda_curry)'}
    for a in actual:
        for k in keys:
            a.pop(k)
    compare_results(expected, actual)


def test_results_union():
    union = search.Union(children=[peter, jane])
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
    query = search.Alternative(children=[peter, jane])

    expected = [{'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': 'Jane', 'peter': '', 'peter_jane': 'Jane'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_root_union():
    query = search.Union(children=[peter, jane])
    query.print(g)
    expected = [{'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': 'Jane', 'peter': '', 'peter_jane': 'Jane'}]

    actual = query.get_results_test(g)
    compare_results(expected, actual)


def test_results_alt():
    union = search.Alternative(children=[peter, jane])
    query = search.Token(children=[union])

    expected = [{'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': 'Jane', 'peter': 'Peter', 'peter_jane': 'Peter'},
                {'jane': '', 'peter': 'Peter', 'peter_jane': 'Peter'}]

    actual = query.get_results_test(g)
    for a in actual:
        a.pop('*Token*')

    compare_results(expected, actual)


def test_results_alt_of_more_than_two():
    union = search.Alternative(children=[amanda, mike, peter, football])
    query = search.Token(children=[union])

    expected = [
        {
            'amanda_mike_peter_football': 'Peter', 'amanda': '', 'mike': '',
            'peter': 'Peter', 'football': ''
        }, {
            'amanda_mike_peter_football': 'Peter', 'amanda': '', 'mike': '',
            'peter': 'Peter', 'football': ''
        }, {
            'amanda_mike_peter_football': 'Amanda', 'amanda': 'Amanda', 'mike': 'Mike',
            'peter': '', 'football': ''
        }, {
            'amanda_mike_peter_football': 'Peter', 'amanda': '', 'mike': '',
            'peter': 'Peter', 'football': 'football'
        }
    ]

    actual = query.get_results_test(g)
    for a in actual:
        a.pop('*Token*')

    compare_results(expected, actual)


def test_results_nested_alt_union():
    union = search.Alternative(children=[jane, search.Union(children=[curry, football, peter])])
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
