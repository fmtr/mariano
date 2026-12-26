from mariano.helpers import document, lemma, sentence


def mentions_jane():
    root = lemma('love', children=['jane'])
    return document(sentence(root))
