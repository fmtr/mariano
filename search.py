import attr
from gremlin_python.process.graph_traversal import __ as x, GraphTraversal
from copy import deepcopy
import hashlib


def copy_traversal(t):
    if t == x:
        return t
    return type(t)(t.graph, t.traversal_strategies, deepcopy(t.bytecode))


def join_traversal(a, b):
    if a == x:
        return b
    if b == x:
        return a
    a, b = copy_traversal(a), copy_traversal(b)
    b.bytecode.step_instructions = a.bytecode.step_instructions + b.bytecode.step_instructions
    return b


def get_hash(s):
    return hashlib.md5(s.encode('utf-8')).hexdigest()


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
class Element:

    @property
    def subtree(self):

        yield self
        for child in self.children:
            # yield child
            yield from child.subtree

    def set_subtree_vars(self):

        children_flat = list(self.subtree)
        # self.subtree_vars=[f'v{i}_{c.lemma}' for i,c in enumerate(children_flat,start=1)]
        # for sv,child in zip(self.subtree_vars,children_flat):
        #     child.var=sv

    def append(self, *children):

        self.children += children
        self.set_subtree_vars()

    def get_match_has(self, stem=x):

        return stem.has('lemma', self.lemma)

    def get_match_has_all(self, stem):

        if not self.root:
            stem = stem.out('dep')

        parent = self.get_match_has(stem)
        hass = [
            parent
            # copy_traversal(parent).repeat(x.out('dep')).emit().fold()
        ]
        for child in self.children:
            child_hma = child.get_match_has_all(stem=x)
            child_hma = [join_traversal(parent, hm) for hm in child_hma]
            hass += child_hma

        return hass

    def get_match_as_subquery(self, stem):

        if not self.root:
            stem = stem.out('dep')

        parent = stem.has('lemma', self.lemma).as_(self.var)

        for child in self.children:
            parent = child.get_match_as_subquery(parent)
            parent = parent.in_('dep')

        return parent

    def get_query(self, g):

        subtree = list(self.subtree)

        vars = []
        for child in subtree:
            vars += [
                child.var,
                # child.var+'_desc'
            ]

        filter_section = self.get_match_as_subquery(g.V())

        for var in vars:
            parent = filter_section.choose(x.select(var), x.select(var),
                                           x.constant([]).as_(var).select(self.var))
        parent = parent.select(*vars)

        return parent
        return self.get_query_projection(filter_section)

    def get_results(self, g):

        return self.get_query(g).toList()

    def get_results_test(self, g):

        results = self.get_results(g)
        return [
            {
                k.rsplit('_',1)[0]:g.V(v).valueMap().toList()[0].get('orth',[None])[0]
                for k, v in result.items()}
            for result in results
        ]

    def get_query_projection(self, stem):

        bys = self.get_match_has_all(x)
        for by in bys:
            stem.by(by)

        return stem

    @property
    def var_prefix(self):
        return self.lemma

    @property
    def var(self):
        return f'{self.var_prefix}_{get_hash(str(id(self)))[:10]}'


@attr.s
class Token(Element):
    pos = attr.ib()
    lemma = attr.ib()
    orth = attr.ib()
    dep = attr.ib()
    orth_phrase = attr.ib()
    orth_phrase_len = attr.ib()
    start = attr.ib()
    end = attr.ib()
    index = attr.ib()
    index_from = attr.ib()
    lefts = attr.ib()
    rights = attr.ib()
    children = attr.ib()
    subtree_vars = attr.ib()

    def to_graph(self, g):
        props = {k: v for k, v in attr.asdict(self).items() if
                 k not in ('lefts', 'rights', 'children')}
        self.vertex = make_token(g, **props)

        children_lat = (
                [['left', child] for child in self.lefts] +
                [['right', child] for child in self.rights]
        )

        vertex_children = {}
        for lat, child in children_lat:
            vertex_child = child.to_graph(g)
            vertex_children[child.index] = vertex_child
            dep = make_dep(g, self.vertex, 'dep', vertex_child, lat=lat)

        # for i1, v1 in vertex_children.items():
        #     for i2, v2 in vertex_children.items():
        #         if i1 == i2 - 1:
        #             make_dep(g, v1, 'seq', v2, lat=lat)

        return self.vertex

    @property
    def root(self):
        return self.dep == 'ROOT'

    @classmethod
    def from_text(cls, text, nlp, dep=None):

        doc = nlp(text)
        token = list(doc.sents)[0].root
        self = cls.from_spacy(token)
        if dep:
            self.dep = dep
        return self

    @classmethod
    def from_spacy(cls, token):

        orth_phrase = ''.join(child.text_with_ws for child in token.subtree).strip()
        return cls(
            pos=token.pos_,
            lemma=token.lemma_,
            orth=token.orth_,
            dep=token.dep_,
            orth_phrase=orth_phrase,
            orth_phrase_len=len(orth_phrase),
            start=token.idx,
            end=token.idx + len(token.orth_),
            index=token.i,
            index_from=token.i - 1,
            lefts=[cls.from_spacy(c) for c in token.lefts],
            rights=[cls.from_spacy(c) for c in token.rights],
            children=[cls.from_spacy(c) for c in token.children],
            subtree_vars=[f'v{c.i}' for c in token.subtree]
        )


@attr.s
class Sentence:
    root = attr.ib()
    text = attr.ib()

    def make_vertex(self, g):
        token = g.addV('sentence')
        for key, value in attr.asdict(self).items():
            if key in ('root'):
                continue
            token.property(key, value)
        return token.next()

    def to_graph(self, g):
        self.vertex = self.make_vertex(g)
        root_vertex = self.root.to_graph(g)
        dep = make_dep(g, self.vertex, 'root', root_vertex)
        return self.vertex

    @classmethod
    def from_spacy(cls, sentence):

        return cls(
            root=Token.from_spacy(sentence.root),
            text=sentence.text
        )


@attr.s
class Document:
    name = attr.ib()
    sentences = attr.ib()

    def make_vertex(self, g):
        token = g.addV('document')
        for key, value in attr.asdict(self).items():
            if key in ('sentences'):
                continue
            token.property(key, value)
        return token.next()

    def to_graph(self, g):
        self.vertex = self.make_vertex(g)
        for sentence in self.sentences:
            vertex_sentence = sentence.to_graph(g)
            dep = make_dep(g, self.vertex, 'sentence', vertex_sentence)
        return self.vertex

    @classmethod
    def from_spacy(cls, document):

        return cls(
            sentences=[Sentence.from_spacy(s) for s in document.sents],
            name=document.text
        )

    @classmethod
    def from_text(cls, text, nlp):

        return cls.from_spacy(nlp(text))


@attr.s
class Union(Element):
    root = True
    operator = 'union'
    children = attr.ib()

    @property
    def var_prefix(self):
        return '_'.join(c.var_prefix for c in self.children)

    def get_match_as_subquery(self, stem):

        if not self.root:
            stem.out('dep')

        children = [child.get_match_as_subquery(x) for child in self.children]
        parent = getattr(stem, self.operator)(*children).as_(self.var)

        return parent.select(self.var)


class Alternative(Union):
    operator = 'coalesce'

    def get_match_as_subquery(self, stem):

        if not self.root:
            stem.out('dep')

        for child in self.children:
            stem.optional(child.get_match_as_subquery(x).in_('dep'))

        fail = x.select('!')

        if len(self.children) == 1:
            terminal = fail
        else:
            child = self.children[-1]
            terminal = x.choose(x.select(child.var), x.select(child.var), fail)

        for child in self.children[1:-1][::-1]:
            terminal = x.choose(x.select(child.var), x.select(child.var), terminal)

        primary_child = self.children[0]
        stem = stem.choose(x.select(primary_child.var), x.select(primary_child.var), terminal)

        return stem.as_(self.var)

        # query = g.V().has(
        #     'lemma',
        #     'love'
        # ).as_('love') \
        #     .optional(x.out('dep').has('lemma', 'peter').as_('peter')) \
        #     .select('love') \
        #     .optional(x.out('dep').has('lemma', 'curry').as_('jane')) \
        #     .choose(
        #         x.select('jane'), x.select('jane'),
        #         x.choose(x.select('peter'), x.select('peter'), x.select('!'))
        # ).as_('jane_peter') \
        #
        #
        #     .choose(x.select('jane'), x.select('jane'), x.constant([]).as_('jane')) \
        #     .choose(x.select('peter'), x.select('peter'), x.constant([]).as_('peter'))
        # # select('love','football','jane','peter')
        # results = query.select('love', 'jane', 'peter', 'jane_peter').toList()
