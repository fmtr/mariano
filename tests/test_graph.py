from search import get_hash
from pathlib import Path
from tempfile import gettempdir
from tests.config import GRAPH_HASH
import graph

PATH_XML=Path(r'/tmp/graph.xml')

g=graph.setup_graph()
con=g.traversal_strategies.traversal_strategies[0].remote_connection

def test_graph_equality():
    con.submit(rf'graph.io(graphml()).writeGraph("{PATH_XML.as_posix()}")')
    xml_str=PATH_XML.read_text(encoding='utf8')
    xml_str_hash=get_hash(xml_str)
    assert GRAPH_HASH==xml_str_hash


