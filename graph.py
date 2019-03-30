import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.structure.graph import Graph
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
import search

def setup_graph(*docs):

    #graph = JanusGraphFactory.open("conf/janusgraph-cql.properties"); g=graph.traversal();mgmt = graph.openManagement();g.V().drop();graph.io(graphson()).readGraph("/mnt/c/repo/mariano/graphson.json");graph.tx().commit();

    global g_test

    if not docs and g_test:
        return g_test

    default_graph = not bool(docs)
    graph = Graph()
    traversal = graph.traversal()
    connection = DriverRemoteConnection('ws://localhost:8182/gremlin', 'g')
    g = traversal.withRemote(connection)
    g.V().drop().toList()
    if not docs:
        docs = [document]

    if default_graph:
        g_test = g

    counter = Counter()
    with open('graphson.json','w') as gs_file:
        for doc in tqdm(docs[:1],unit='document',desc='Indexing'):
            doc = doc.strip().splitlines()
            doc = ' '.join(doc)
            doc = nlp(doc)


            for sent in doc.sents:
                token=sent.root
                token_graph=search.Token.from_spacy(token)
                token_graph.to_graphson(writer=gs_file.write,counter=counter)

        #from tests.tools import to_python
        #doc=search.Document.from_spacy(doc)

        #stem=doc.to_graph_lazy(g)
        #stem.toList()
        #py=to_python(stem)

    return g

setup_graph()