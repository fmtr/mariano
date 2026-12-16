import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.driver.serializer import GraphSONSerializersV3d0
from gremlin_python.process.anonymous_traversal import traversal
from tqdm import tqdm
import attr
from gremlin_python.process.graph_traversal import __ as x, GraphTraversal
from gremlin_python.structure.graph import Vertex
from gremlin_python.process.traversal import Bytecode, P, T, Pop, Order, Scope
from copy import deepcopy
import hashlib
#from tools import to_python, flatten_instructions
import pandas as pd
#from graph import nlp
from collections import OrderedDict, Counter
from tqdm import tqdm
import spacy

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
Mike dislikes London.
Peter loves rugby, cakes, woodpeckers and nice beer.
Bill likes pie but not beer.
"""

g_test = None

def as_tags(*keys):
    return {'tags': set(keys)}

import attr
from mariano import search

def setup_graph(*docs):

    #graph = JanusGraphFactory.open("conf/janusgraph-cql.properties"); g=graph.traversal();mgmt = graph.openManagement();g.V().drop();graph.io(graphson()).readGraph("/mnt/c/repo/mariano/graphson.json");graph.tx().commit();

    global g_test

    if not docs and g_test:
        return g_test

    default_graph = not bool(docs)
    connection = DriverRemoteConnection(
        'ws://localhost:8182/gremlin', 'g', message_serializer=GraphSONSerializersV3d0()
    )
    g = traversal().with_(connection)
    load_documents(g, docs or (document,))
    if default_graph:
        g_test = g
    return g


def load_documents(g, docs):
    g.V().drop().iterate()
    for doc in tqdm(docs, unit='document', desc='Indexing'):
        text = ' '.join(doc.strip().splitlines())
        search.Document.from_spacy(nlp(text)).to_graph(g)