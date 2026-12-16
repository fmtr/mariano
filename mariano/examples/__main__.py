from corio import env
from gremlin_python.process.anonymous_traversal import traversal

from mariano.embedded_graph import EmbeddedConnection
from mariano.examples.queries import acquisitions, lists, storage
from mariano.graph import document, load_documents


def main():
    """

    Run the examples in a new in-memory graph, never on the local server.

    """
    connection = EmbeddedConnection(env.get('MARIANO_JANUSGRAPH_LIB'))
    try:
        g = traversal().with_(connection)
        load_documents(g, (acquisitions.text, storage.text, document))
        for query in (acquisitions.acquisitions(), storage.storage(), lists.preferences()):
            print(query.get_results_cols(g).to_string(index=False))
    finally:
        connection.close()


if __name__ == '__main__':
    main()
