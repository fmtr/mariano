import attr
from gremlin_python.process.graph_traversal import __ as x


def make_token(g, **kwargs):
    token = g.addV('token')
    for key, value in kwargs.items():
        token.property(key, value)
    return token.next()


def make_dep(g, parent, dep, child, **kwargs):
    dep = g.V(parent).addE(dep)
    for key, value in kwargs.items():
        dep.property(key, value)
    dep = dep.to(g.V(child))
    return dep.next()


@attr.s
class Token:
    pos = attr.ib()
    lemma = attr.ib()
    orth = attr.ib()
    dep = attr.ib()
    orth_phrase = attr.ib()
    start = attr.ib()
    end = attr.ib()
    index = attr.ib()
    index_from = attr.ib()
    lefts = attr.ib()
    rights = attr.ib()
    childen = attr.ib()

    def to_graph(self, g):
        self.vertex = make_token(g, **attr.asdict(self))

        children_lat = (
                [['left', child] for child in self.lefts] +
                [['right', child] for child in self.rights]
        )

        vertex_children = {}
        for lat, child in children_lat:
            vertex_child = child.to_graph(g)
            vertex_children[child.index] = vertex_child
            dep = make_dep(g, self.vertex, 'dep', vertex_child, lat=lat)

        for i1, v1 in vertex_children.items():
            for i2, v2 in vertex_children.items():
                if i1 == i2 - 1:
                    make_dep(g, v1, 'seq', v2, lat=lat)

        return self.vertex

    def get_lookahead(self, stem=x):

        parent = stem.has('lemma', self.lemma)
        children = [c.get_lookahead(stem=x.out('dep')) for c in self.childen]

        if children:
            parent = parent.and_(*children)

        return parent

    def get_neg_lookahead_children(self, stem=x):

        if not self.childen:
            return None

        parent = stem.out('dep')
        children = [c.get_lookahead(stem=x) for c in self.childen]

        return parent.where(
            x.not_(
                x.or_(
                    *children
                )
            )
        )

    def get_non_child_desc(self, stem=x):

        return stem.repeat(self.get_neg_lookahead_children()).emit().dedup()

    @classmethod
    def from_text(cls, text, nlp):

        doc = nlp(text)
        token = list(doc.sents)[0].root
        return cls.from_spacy(token)

    @classmethod
    def from_spacy(cls, token):
        return cls(
            pos=token.pos_,
            lemma=token.lemma_,
            orth=token.orth_,
            dep=token.dep_,
            orth_phrase=''.join(child.text_with_ws for child in token.subtree).strip(),
            start=token.idx,
            end=token.idx + len(token.orth_),
            index=token.i,
            index_from=token.i - 1,
            lefts=[cls.from_spacy(c) for c in token.lefts],
            rights=[cls.from_spacy(c) for c in token.rights],
            childen=[cls.from_spacy(c) for c in token.children],
        )
