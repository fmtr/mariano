import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph
from gremlin_python.process.traversal import Bytecode, P, T

import search

# load_statics(globals())

nlp = spacy.load('en_core_web_sm')
graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
g.V().drop().toList()

document = """
Mike loves Amanda.
Peter loves football.
Peter loves thin Jane.
""".strip().splitlines()
document = ' '.join(document)
doc = nlp(document)
search.Document.from_spacy(doc).to_graph(g)

def get_ids(verteces):
    return set([v.id for v in verteces])


token=search.Token.from_text('Peter loves thin Jane',nlp=nlp)
#ma=token.get_match_has_all(x)
query=token.get_query(g)
results=query.toList()