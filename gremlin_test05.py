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




result=g.V().has('lemma','love').as_('a').out('dep').has('lemma','jane').as_('a')\
    .select(all_,'a').order(local).by('orth_phrase_len', decr).limit(local, 1)#.toList()

print(result.toList())

g.V().has(
    'lemma',
    'love'
).as_(
    'love_51b13ef303'
).as_(
    'peter_jane_db43e66bde'
).optional(
    x.out(
        'dep'
    ).has(
        'lemma',
        'peter'
    ).has(
        'dep',
        'nsubj'
    ).as_(
        'peter_8190e0eabc'
    )
).as_(
    'peter_jane_db43e66bde_opt'
).select(
    'peter_jane_db43e66bde'
).optional(
    x.out(
        'dep'
    ).has(
        'lemma',
        'jane'
    ).has(
        'dep',
        'dobj'
    ).as_(
        'jane_850430bf00'
    )
).as_(
    'peter_jane_db43e66bde_opt'
).select(
    'peter_jane_db43e66bde'
).select(
    Pop.all_,
    'peter_jane_db43e66bde_opt'
).order(
    Scope.local
).by(
    'orth_phrase_len',
    Order.decr
).limit(
    Scope.local,
    1
).as_(
    'peter_jane_db43e66bde'
).select(
    'love_51b13ef303'
).choose(
    x.select(
        'love_51b13ef303'
    ),
    x.select(
        'love_51b13ef303'
    ),
    x.constant(
        []
    ).as_(
        'love_51b13ef303'
    )
).choose(
    x.select(
        'peter_jane_db43e66bde'
    ),
    x.select(
        'peter_jane_db43e66bde'
    ),
    x.constant(
        []
    ).as_(
        'peter_jane_db43e66bde'
    )
).choose(
    x.select(
        'peter_8190e0eabc'
    ),
    x.select(
        'peter_8190e0eabc'
    ),
    x.constant(
        []
    ).as_(
        'peter_8190e0eabc'
    )
).choose(
    x.select(
        'jane_850430bf00'
    ),
    x.select(
        'jane_850430bf00'
    ),
    x.constant(
        []
    ).as_(
        'jane_850430bf00'
    )
).select(
    'love_51b13ef303',
    'peter_jane_db43e66bde',
    'peter_8190e0eabc',
    'jane_850430bf00'
)