from mariano import search
from mariano.labels import Dep, Pos, Take


def process_content(c):
    return lemma(c) if type(c) is str else c


def process_contents(contents):
    return [process_content(c) for c in contents]


def token(text_field, text=None, children=None, negated=False, dep=None, tag=None, pos=None, tense=None):
    args = {
        text_field: text,
        'negated': negated,
        'dep': dep,
        'tag': tag,
        'pos': pos,
        'tense': tense,
        'children': process_contents(children or [])
    }
    return search.Token(**args)


def noun(children=None, negated=False, dep=None, tag=None):
    return token('lemma', text=None, children=children, negated=negated, dep=dep, tag=tag, pos=Pos.NOUN)

def verb(children=None, negated=False, dep=None, tag=None):
    return token('lemma', text=None, children=children, negated=negated, dep=dep, tag=tag, pos=Pos.VERB)


def word(text=None, children=None, negated=False, dep=None, tag=None, pos=None):
    return token('text_lower', text=text, children=children, negated=negated, dep=dep, tag=tag, pos=pos)


def word_cs(text=None, children=None, negated=False, dep=None, tag=None, pos=None):
    return token('text',  text=text, children=children, negated=negated, dep=dep, tag=tag, pos=pos)


def lemma(text=None, children=None, negated=False, dep=None, tag=None, pos=None, tense=None):
    return token('lemma',  text=text, children=children, negated=negated, dep=dep, tag=tag, pos=pos, tense=tense)


def phrase(*terms: str | search.Token, head: int = 0) -> search.Phrase:
    """

    Match adjacent terms, attaching the phrase to its parent through the
    term at the given zero-based position. Strings stand for lemmas.

    """
    contents = process_contents(terms)
    return search.Phrase(contents=contents, head=contents[head])


def sentence(root: str | search.Token | None = None) -> search.Sentence:
    return search.Sentence(root=process_content(root))


def document(*sentences: search.Sentence | search.Container) -> search.Document:
    return search.Document(sentences=list(sentences))


def union(*contents, children=None):
    return search.Union(contents=process_contents(contents),
                        children=process_contents(children or []))


def alt(*contents, children=None, take=Take.FIRST):
    return search.Alternative(contents=process_contents(contents),
                        children=process_contents(children or []), take=take)


def neg(item, children=None):
    return search.Not(item=process_content(item), children=process_contents(children or []))


def repeat(item, children=None, take=Take.FIRST, limit=None):
    return search.Repeat(item=process_content(item), children=process_contents(children or []),
                         take=take, limit=limit)

def opt(item, children=None):
    return search.Optional(item=process_content(item), children=process_contents(children or []))


def ident():
    return search.Identity()


def coordinated(children=None) -> search.Union:
    """

    Match the current token and each term reachable by conjunction edges.
    Apply any child constraints separately to each term.

    """
    return union(ident(), repeat(word(dep=Dep.CONJ)), children=children)