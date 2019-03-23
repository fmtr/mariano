import spacy
from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.structure.graph import Graph
from tqdm import tqdm

from search import  Document

# load_statics(globals())
nlp = spacy.load('en')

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
"""

g_test = None


def setup_graph(*docs):
    global g_test

    if not docs and g_test:
        return g_test

    default_graph = not bool(docs)

    # from gremlin_python.driver.client import Client
    # client = Client('ws://localhost:8182/gremlin', 'g')
    # schema_def = """
    # mgmt = graph.openManagement()
    # # mgmt.getEdgeLabel('dep').remove()
    # dep = mgmt.makeEdgeLabel('dep').make()
    # mgmt.commit()
    # """
    #
    # # node_id = mgmt.makePropertyKey('node_id').dataType(String.class).cardinality(Cardinality.SINGLE).make()
    # result_set = client.submit(schema_def)
    # result_set.all()
    # client.close()

    graph = Graph()
    traversal = graph.traversal()
    connection = DriverRemoteConnection('ws://localhost:8182/gremlin', 'g')
    g = traversal.withRemote(connection)
    g.addV().next()
    g.V().propertyMap().toList()
    g.V().drop().toList()
    #connection.submit(f"graph.openManagement().get('cache.db-cache')")
    #saturn = g.V().has('name', 'saturn').toList()
    #g.V().toList()
    #g.addV().toList()

#g.addV().addE('dep')
#graph = JanusGraphFactory.open("conf/janusgraph-cql.properties"); g=graph.traversal();mgmt = graph.openManagement()


    if not docs:
        docs = [document]

    for prop in 'tense', 'dep', 'lemma', 'pos':
        ...
        #connection.submit(f"graph.createIndex('{prop}',Vertex.class)")



    g.V().propertyMap().toList()

    for doc in tqdm(docs,unit='document',desc='Indexing'):
        doc = doc.strip().splitlines()
        doc = ' '.join(doc)
        doc = nlp(doc)
        Document.from_spacy(doc).to_graph(g)
        #graph.createIndex('name',Vertex.class)

    #for prop in 'tense', 'dep', 'lemma', 'pos':
    #    connection.submit(f"graph.createIndex('{prop}',Vertex.class)")
    #connection.submit(r'graph.getIndexedKeys(Vertex.class)')

    if default_graph:
        g_test = g
    return g

setup_graph()