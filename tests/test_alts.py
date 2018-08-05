import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T
import textwrap
from tools import to_python

import search

# load_statics(globals())
nlp = spacy.load('en_core_web_sm')


# I hope that a study of very long sentences will arm you with strategies that are almost as diverse as the sentences themselves, such as: starting each clause with the same word, tilting with dependent clauses toward a revelation at the end, padding with parentheticals, showing great latitude toward standard punctuation, rabbit-trailing away from the initial subject, encapsulating an entire life, and lastly, as this sentence is, celebrating the list.
# Safaa Boular, 18, of Vauxhall, London, was convicted of preparing terrorism acts at home after failing to travel to Syria to join Islamic State militants.
document = """
Mike loves Amanda.
Peter loves football.
Peter loves thin Jane.
Peter loves hot curry.
""".strip().splitlines()
document = ' '.join(document)

graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()
doc = nlp(document)
search.Document.from_spacy(doc).to_graph(g)

peter = search.Token.from_text('Peter', nlp, dep='nsubj')
jane = search.Token.from_text('Jane', nlp, dep='dobj')
amanda = search.Token.from_text('Amanda', nlp, dep='dobj')
football = search.Token.from_text('football', nlp, dep='dobj')
football2 = search.Token.from_text('football', nlp, dep='dobj')
# footballs = search.Token.from_text('footballs', nlp, dep='dobj')
curry = search.Token.from_text('hot curry', nlp, dep='dobj')
dancing = search.Token.from_text('dancing', nlp, dep='dobj')
mary_or_football = search.Alternative([
    jane, search.Union([curry, football,peter])
    # curry, dancing
])

def test_results_format():
    for result in mary_or_football.get_results_test(g):
        print(result)

