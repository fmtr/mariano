from mariano import search
import en_core_web_lg
from itertools import chain

from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import GraphTraversal, GraphTraversalSource
from gremlin_python.process.traversal import Bytecode, P, T
from gremlin_python.structure.graph import Graph, Vertex
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.statics import load_statics
import en_core_web_lg
# load_statics(globals())
import numpy as np

nlp = en_core_web_lg.load()
graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()


def get_root(doc):
    return list(doc.sents)[0].root


def get_sim(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


LONG_SENT = "Peter madly loved plump Mary but before long found himself bored with her and even thought she smelled. The next week he went fishing. Peter likes girls between 1m and 2m tall."
doc = nlp(LONG_SENT)
# token=search.Token.from_spacy(get_root(doc))
# token.to_graph(g)
for sent in doc.sents:
    search.Sentence.from_spacy(sent).to_graph(g)
search.Token.from_text("Amy loved Steve", nlp).to_graph(g)
search.Token.from_text("Fanny loved Jardine", nlp).to_graph(g)
search.Token.from_text("Peter hated Mary", nlp).to_graph(g)

search_term = "Peter loved Mary"

search_token = search.Token.from_text(search_term, nlp)
# trav=search_token.get_lookahead()
# get_non_child_desc=search_token.get_non_child_desc(stem=x)
# v=g.V().union(trav).union(x.identity(),get_non_child_desc).toList()
#
v = g.V().match(
    # x.as_('g').identity(),
    x.as_('root').has('lemma', 'love'),
    x.as_('root').out('dep').coalesce(
        x.union(
            x.has('lemma', 'peter').store('x'), x.has('lemma', 'frank').store('y')
        )
    ).as_('p'),
    x.as_('root').out('dep').coalesce(
        x.union(
            x.has('lemma', 'jane').where(
                x.and_(
                    x.out('dep').has('lemma', 'plump').store('pl_alt'),
                    x.out('dep').has('lemma', 'plump').store('pl_alt'),
                )
            )
        )
    ).as_('m'),
    x.as_('m').out('dep').has('lemma', 'plump').as_('pl'),
    # x.as_('root').repeat(x.out('dep')).emit().hasId(x.select('p')).fold().as_('roota'),
).select('root', 'p', 'm', 'pl', 'x', 'y', 'pl_alt');
print(v.toList())

# v = g.V().has('lemma', 'love').and_(
#
#     x.out('dep').has('lemma', 'peter').store('peter'),
#     x.out('dep').has('lemma', 'jane').store('jane')
# ).in_('dep').store('love').cap('love', 'peter', 'jane')
# print(v.toList())

v = g.V().match(
    # x.as_('g').identity(),
    x.as_('root').has('lemma', 'love'),

    x.as_('root').union(
        x.match(
            x.as_('root').out('dep').has('lemma', 'jane').as_('m'),
            x.as_('root').match(
                #x.as_('m2').identity(),
                x.as_('m').out('dep').has('lemma', 'plump').as_('pl')
            )
        ),
        x.match(
            x.as_('root').out('dep').has('lemma', 'peter').as_('p')
        ),
        # x.as_('m').out('dep').has('lemma', 'plump').as_('pl'),
        # x.as_('root').repeat(x.out('dep')).emit().hasId(x.select('p')).fold().as_('roota'),
    ).as_('malt')
)  # .select('root', 'm', 'pl', 'malt');
print(v.toList())

query = search_token.get_query(g)
cqueries = search_token.get_subquery('root')
print(query.toList())
print(get_sim(nlp.vocab['hates'].vector, nlp.vocab['loved'].vector))

sent = list(doc.sents)[0]

# document=search.Document.from_spacy(doc)
# document.to_graph(g)

peter = search.Token.from_text('Peter', nlp, dep='nsubj')
# peter.var='v0'
mary = search.Token.from_text('Mary', nlp, dep='dobj')
# jane.var='v2'
loved = search.Token.from_text('loved', nlp)
# loved.var='v1'

loved.append(peter, mary)
# loved.subtree_vars=[c.var for c in loved.children]
loved_st = list(loved.get_subtree)
query_n = loved.get_query(g)
print(query)
print(query_n)
query_n.toList()
