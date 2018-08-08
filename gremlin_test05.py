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




result=g.V().as_(
    '*Token*_96a940e9ae'
).as_(
    'peter_jane_b7694d3a48'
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
        'peter_6c7ff56b73'
    ).select(
        'peter_jane_b7694d3a48'
    )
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
        'jane_1e6a958e5f'
    ).select(
        'peter_jane_b7694d3a48'
    )
).choose(
    x.select(
        'peter_6c7ff56b73'
    ),
    x.select(
        'peter_6c7ff56b73'
    ),
    x.choose(
        x.select(
            'jane_1e6a958e5f'
        ),
        x.select(
            'jane_1e6a958e5f'
        ),
        x.select(
            '!'
        )
    )
).as_(
    'peter_jane_b7694d3a48'
).select(
    '*Token*_96a940e9ae'
).choose(
    x.select(
        '*Token*_96a940e9ae'
    ),
    x.select(
        '*Token*_96a940e9ae'
    ),
    x.constant(
        []
    ).as_(
        '*Token*_96a940e9ae'
    )
).choose(
    x.select(
        'peter_jane_b7694d3a48'
    ),
    x.select(
        'peter_jane_b7694d3a48'
    ),
    x.constant(
        []
    ).as_(
        'peter_jane_b7694d3a48'
    )
).choose(
    x.select(
        'peter_6c7ff56b73'
    ),
    x.select(
        'peter_6c7ff56b73'
    ),
    x.constant(
        []
    ).as_(
        'peter_6c7ff56b73'
    )
).choose(
    x.select(
        'jane_1e6a958e5f'
    ),
    x.select(
        'jane_1e6a958e5f'
    ),
    x.constant(
        []
    ).as_(
        'jane_1e6a958e5f'
    )
).select(
    '*Token*_96a940e9ae',
    'peter_jane_b7694d3a48',
    'peter_6c7ff56b73',
    'jane_1e6a958e5f'
).toList()

print(result)