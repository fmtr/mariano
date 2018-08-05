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

peter = search.Token.from_text('Peter', nlp, dep='nsubj')
jane = search.Token.from_text('Jane', nlp, dep='dobj')
football = search.Token.from_text('football', nlp, dep='dobj')
football2 = search.Token.from_text('football', nlp, dep='dobj')
# footballs = search.Token.from_text('footballs', nlp, dep='dobj')
curry = search.Token.from_text('hot curry', nlp, dep='dobj')
dancing = search.Token.from_text('dancing', nlp, dep='dobj')
mary_or_football = search.Union([
    jane, football, football2, search.Union([curry, dancing])
    # curry, dancing
])
loved = search.Token.from_text('love', nlp)

#loved.append(peter, mary_or_football)

query = loved.get_query(g)
results = query.toList()

peter_or_jane=search.Alternative([curry,search.Union([jane,peter])])
loved.append(peter_or_jane)
query=loved.get_query(g)
results=query.toList()

print(to_python(query))

query_simple = g.V().has('lemma', 'love').union(x.out('dep').has('lemma', 'jane'),
                                                x.out('dep').has('lemma', 'football'))

# results_qs=query_simple.toList()

query = g.V().has(
    'lemma',
    'love'
).as_('love') \
    .optional(x.out('dep').has('lemma', 'peter').as_('peter')) \
    .in_('dep')\
    .optional(x.out('dep').has('lemma', 'curry').as_('jane')) \
    .choose(
        x.select('jane'), x.select('jane'),
        x.choose(x.select('peter'), x.select('peter'),x.select('!'))
    ).as_('jane_peter')\
 .choose(x.select('jane'), x.select('jane'), x.constant([]).as_('jane'))\
 .choose(x.select('peter'),x.select('peter'),x.constant([]).as_('peter'))
# select('love','football','jane','peter')
results = query.select('love','jane','peter','jane_peter').toList()

print(to_python(query))

query = g.V().has(
    'lemma',
    'love'
).as_('love').out('dep').has('lemma', 'peter').as_('peter').select('love','peter').by('orth_phrase_len')

results = query.toList()


