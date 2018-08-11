import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T, Pop
import textwrap
from tools import to_python

import search

from gremlin_python.statics import load_statics
load_statics(globals())


nlp = spacy.load('en_core_web_sm')
graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()

# I hope that a study of very long sentences will arm you with strategies that are almost as diverse as the sentences themselves, such as: starting each clause with the same word, tilting with dependent clauses toward a revelation at the end, padding with parentheticals, showing great latitude toward standard punctuation, rabbit-trailing away from the initial subject, encapsulating an entire life, and lastly, as this sentence is, celebrating the list.
# Safaa Boular, 18, of Vauxhall, London, was convicted of preparing terrorism acts at home after failing to travel to Syria to join Islamic State militants.
document = """
Mike loves Amanda.
Peter loves football.
Peter loves thin Jane.
Peter loves hot curry.
""".strip().splitlines()
document = ' '.join(document)
doc = nlp(document)
search.Document.from_spacy(doc).to_graph(g)


def get_ids(verteces):
    return set([v.id for v in verteces])


# token=search.Token.from_text('Peter loves Jane',nlp=nlp)
# ma=token.get_match_has_all(x)
# query=token.get_query(g)
# results=query.toList()




#
#
# result=g.V().union(x.has('lemma','peter').as_('peter')).fold().unfold().select('peter')
#
# result=print(result.toList())

query=g.V().has(
    'lemma',
    'love'
).as_(
    'love_95fb989a46'
).repeat(
    x.out(
        'dep'
    ).as_(
        '*Token*_148dbae539'
    ).simplePath()
).emit().select(
    'love_95fb989a46'
).choose(
    x.select(
        'love_95fb989a46'
    ),
    x.select(
        'love_95fb989a46'
    ),
    x.constant(
        []
    ).as_(
        'love_95fb989a46'
    )
).choose(
    x.select(
        '*Token*_b12a3a7001'
    ),
    x.select(
        '*Token*_b12a3a7001'
    ),
    x.constant(
        []
    ).as_(
        '*Token*_b12a3a7001'
    )
).choose(
    x.select(
        '*Token*_148dbae539'
    ),
    x.select(
        '*Token*_148dbae539'
    ),
    x.constant(
        []
    ).as_(
        '*Token*_148dbae539'
    )
).select(
    'love_95fb989a46',
    '*Token*_b12a3a7001',
    '*Token*_148dbae539'
)
results=query.toList()
print(results)
results
g