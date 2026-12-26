import os

from corio import Path, env
from gremlin_python.process.anonymous_traversal import traversal
import pytest

from mariano.graph import document, load_documents, setup_graph


@pytest.fixture(scope='session')
def graph():
    local = Path('.janusgraph.toml')
    if local.is_file():
        settings = local.read_data()
        for key in ('JAVA_HOME', 'MARIANO_JANUSGRAPH_LIB'):
            os.environ.setdefault(key, settings[key])

    lib_dir = env.get('MARIANO_JANUSGRAPH_LIB', default=None)
    if lib_dir is None:
        yield setup_graph()
        return

    from mariano.embedded_graph import EmbeddedConnection

    connection = EmbeddedConnection(lib_dir)
    try:
        g = traversal().with_(connection)
        load_documents(g, (document,))
        yield g
    finally:
        connection.close()
