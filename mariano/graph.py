from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.driver.serializer import GraphSONSerializersV3d0
from gremlin_python.process.anonymous_traversal import traversal
from tqdm import tqdm

from mariano.search import Document, nlp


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
    """

    Replace the local Gremlin test graph, reusing the default sample when cached.

    """
    global g_test
    if not docs and g_test:
        return g_test

    connection = DriverRemoteConnection(
        'ws://localhost:8182/gremlin', 'g', message_serializer=GraphSONSerializersV3d0()
    )
    g = traversal().with_(connection)
    load_documents(g, docs or (document,))
    g_test = None if docs else g
    return g


def load_documents(g, docs):
    """

    Delete all vertices in a disposable graph and index one document per input string.

    """
    g.V().drop().iterate()
    for doc in tqdm(docs, unit='document', desc='Indexing'):
        text = ' '.join(doc.strip().splitlines())
        Document.from_text(text, nlp).to_graph(g)
