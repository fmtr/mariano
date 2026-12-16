import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.structure.graph import Graph

from mariano import search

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

query = g.V().match(
    x.as_('l').has('lemma', 'love').as_('l'),
    x.as_('l').match(
        x.as_('l').union(
            x.as_('p').out('dep').has('lemma', 'peter').as_('p'),
            #x.as_('l').out('dep').has('lemma', 'mike').as_('pm')
        )
    ).as_('peter_alt')
)#.select('l', 'peter_alt','m')
results = query.toList()
