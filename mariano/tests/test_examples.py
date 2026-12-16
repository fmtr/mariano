from gremlin_python.process.traversal import P
import pytest

from mariano.examples.queries import acquisitions, lists, storage
from mariano.experimental.concepts import annotate
from mariano.graph import Document, nlp
from mariano.labels import Edge, Label
from mariano.helpers import lemma, union


@pytest.fixture
def stories(graph):
    existing = graph.V().id_().to_list()
    for text in (acquisitions.text, storage.text):
        Document.from_text(text.strip(), nlp).to_graph(graph)
    yield graph
    graph.V().has_id(P.without(existing)).drop().iterate()


def test_active_acquisitions(stories):
    rows = acquisitions.acquisitions().get_results_cols(stories)
    assert list(rows.columns) == ['Acquirer', 'Target']
    assert sorted(rows.itertuples(index=False, name=None)) == [
        ('Alice', 'Atlas'), ('Alice', 'Delta'), ('Atlas', 'Orion'),
    ]


def test_location_phrases(stories):
    rows = storage.storage().get_results_cols(stories)
    assert sorted(rows.itertuples(index=False, name=None)) == [
        ('Brian', 'wine', 'his cellar'), ('Brian', 'wine', 'his underground room'),
    ]


def test_list_includes_head_and_unmodified_terms(graph):
    rows = lists.preferences().get_results_cols(graph).fillna('')
    assert sorted(zip(rows.Object, rows.Description)) == [
        ('Jane', 'thin'), ('beer', 'nice'), ('cakes', ''), ('curry', 'hot'),
        ('football', ''), ('rugby', ''), ('woodpeckers', ''),
    ]


def test_repeated_concept_annotation(stories):
    pattern = union('cellar', lemma('room', children=['underground']))
    annotate(stories, 'cellar', pattern)
    annotate(stories, 'cellar', pattern)
    concepts = stories.V().has_label(Label.CONCEPT.value).has('name', 'cellar')
    assert concepts.count().next() == 1
    terms = stories.V().has_label(Label.CONCEPT.value).in_(Edge.DENOTES.value).values('text').to_list()
    assert sorted(terms) == ['cellar', 'cellar', 'room']
