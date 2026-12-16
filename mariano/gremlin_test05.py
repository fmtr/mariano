import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T, Pop
import textwrap
from mariano.tools import to_python

from mariano import search

from gremlin_python.statics import load_statics

load_statics(globals())

nlp = spacy.load('en_core_web_sm')
graph = Graph()
traversal = graph.traversal()
con=DriverRemoteConnection('ws://localhost:8182/gremlin', 'g')
g = traversal.withRemote(con)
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

# query = g.V().has(
#     'lemma',
#     'love'
# ).where(x.out(
#     'dep'
# ).has('lemma','jane').as_('where_jane'))
# results = query.select('where_jane').toList()
#print(results)
#results
def make_token(g, **kwargs):
    token = g.addV('token')
    for key, value in kwargs.items():
        if value is not None:
            token.property(key, value)
    return token
g
v=make_token(g,test=['a','b','c'])
to_python(v)

q=g.V().has('lemma','love').as_('e').as_('e_vm').select('e').out('dep').union(x.has('lemma','peter').as_('p').store('ps'),x.has('lemma','jane').as_('j'))
r=q.select(Pop.all_,'e').as_('entity').select(Pop.first,'e').path().toList()

subgraph = g.E().hasLabel('dep').subgraph('subGraph').cap('subGraph').next()
subgraph_loves=g.V().has('lemma','love').outE().subgraph('subGraph').cap('subGraph').next()
from gremlin_python.structure.io.graphsonV3d0 import GraphSONWriter, BytecodeSerializer
GraphSONWriter().toDict(dict(token='test',prop='val'))
q=g.V().has('lemma','peter').as_('test')
BytecodeSerializer().dictify(q.bytecode,GraphSONWriter())
GraphSONWriter().writeObject(g.V().repeat(x.out()).times(2).name)
GraphSONWriter().writeObject(subgraph)
r=q.toList()
q.side_effects
con.submit(r'graph.io(graphml()).writeGraph("d:/graph.graphml")')



#g.V().has('lemma','cellar').toList()

