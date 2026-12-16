from mariano.graph import nlp
from mariano.labels import Dep, Pos, Side, Tag, Tense
from mariano.search import Token


def test_parser_and_tagger_coverage():
    assert set(nlp.pipe_labels['parser']) <= set(Dep)
    assert set(nlp.pipe_labels['tagger']) <= set(Tag)


def test_token_labels_survive_dictionary_round_trip():
    token = Token.from_text('Birds nested.', nlp)
    data = token.to_dict()
    assert type(data['dep']) is str
    assert type(data['children'][0]['pos']) is str
    assert 'parent' not in data['children'][0]
    restored = Token.from_dict(data)
    assert restored.dep is Dep.ROOT
    assert restored.pos is Pos.VERB
    assert restored.tag is Tag.VBD
    assert restored.tense is Tense.PAST
    assert restored.children[0].laterality is Side.LEFT
    assert restored.children[0].dep is Dep.NSUBJ


def test_multiple_roles_survive_dictionary_round_trip():
    data = Token(dep=[Dep.NSUBJ, Dep.DOBJ]).to_dict()
    assert all(type(role) is str for role in data['dep'])
    restored = Token.from_dict(data)
    assert restored.dep[0] is Dep.NSUBJ
    assert restored.dep[1] is Dep.DOBJ
