import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.structure.graph import Graph

import search

# load_statics(globals())
nlp = spacy.load('en_core_web_lg')

# I hope that a study of very long sentences will arm you with strategies that are almost as diverse as the sentences themselves, such as: starting each clause with the same word, tilting with dependent clauses toward a revelation at the end, padding with parentheticals, showing great latitude toward standard punctuation, rabbit-trailing away from the initial subject, encapsulating an entire life, and lastly, as this sentence is, celebrating the list.
# Safaa Boular, 18, of Vauxhall, London, was convicted of preparing terrorism acts at home after failing to travel to Syria to join Islamic State militants.
document = """
Mike loved Amanda.
Peter loves football.
Peter loves thin Jane.
Peter loves hot curry.
Phil hates grim London.
Mike dislikes London.
Peter loves rugby, cakes, woodpeckers and nice beer.
Bill likes pie but not beer.
"""

g_test = None


def setup_graph(*docs):
    global g_test

    if not docs and g_test:
        return g_test

    default_graph = not bool(docs)

    graph = Graph()
    traversal = graph.traversal()
    g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
    g.V().drop().toList()

    if not docs:
        docs = [document]

    for doc in docs:
        doc = doc.strip().splitlines()
        doc = ' '.join(doc)
        doc = nlp(doc)
        search.Document.from_spacy(doc).to_graph(g)

    if default_graph:
        g_test = g
    return g
