import search
import en_core_web_lg
from itertools import chain

from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import GraphTraversal, GraphTraversalSource
from gremlin_python.process.traversal import Bytecode, P, T
from gremlin_python.structure.graph import Graph, Vertex
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.statics import load_statics
import en_core_web_lg
#load_statics(globals())

nlp = en_core_web_lg.load()

graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()


def get_root(doc):
    return list(doc.sents)[0].root


LONG_SENT="Peter madly loved plump Mary but before long found himself bored with her and even thought she smelled"
doc = nlp(LONG_SENT)
token=search.Token.from_spacy(get_root(doc))
token.to_graph(g)
search.Token.from_text("Amy loved Steve",nlp).to_graph(g)
search.Token.from_text("Fanny loved Jardine",nlp).to_graph(g)

search_term="Peter loved Mary"

search_token=search.Token.from_text(search_term,nlp)
trav=search_token.get_lookahead()
get_non_child_desc=search_token.get_non_child_desc(stem=x)
v=g.V().union(trav).union(x.identity(),get_non_child_desc).toList()

v=g.V().match(
    #x.as_('g').identity(),
    x.as_('root').has('lemma','love'),
    x.as_('root').out('dep').has('lemma', 'peter').as_('p'),
    x.as_('root').out('dep').has('lemma', 'mary').as_('m').out('dep').has('lemma','plump').as_('pl'),
    #x.as_('m'),
    #x.as_('root').repeat(x.out('dep')).emit().hasId(x.select('p')).fold().as_('roota'),
).select('root','p','m','pl','roota').toList(); print(v)


