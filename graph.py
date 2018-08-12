import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T, Pop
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
Mike dislikes London.
Peter loves rugby, cakes, woodpeckers and nice beer.
Bill likes pie but not beer.
""".strip().splitlines()
document = ' '.join(document)
#Peter loves rugby, cakes and nice beer.
graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()
doc = nlp(document)
search.Document.from_spacy(doc).to_graph(g)

#results=g.V().hasLabel('token').as_('first').index_w.as_('fw').select('first').repeat(x.union(x.out('dep'),x.in_('dep'))).emit().has('index_from',P.eq(x.select('fw')))
#.select('first','fw', 'second','sw')
