import attr
from gremlin_python.process.graph_traversal import __ as x
from copy import deepcopy

def copy_traversal(t):
    return type(t)(t.graph, t.traversal_strategies, deepcopy(t.bytecode))

def join_traversal(a,b):
    a,b=copy_traversal(a),copy_traversal(b)
    b.bytecode.step_instructions = a.bytecode.step_instructions + b.bytecode.step_instructions
    return b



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
            #yield child
            yield from child.subtree

    def set_subtree_vars(self):

        children_flat=list(self.subtree)
        self.subtree_vars=[f'v{i}_{c.lemma}' for i,c in enumerate(children_flat,start=1)]
        for sv,child in zip(self.subtree_vars,children_flat):
            child.var=sv

    def append(self,*children):

        self.children+=children
        self.set_subtree_vars()

@attr.s
class Token(Element):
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
    children = attr.ib()
    subtree_vars = attr.ib()



    def to_graph(self, g):
        props={k:v for k,v in attr.asdict(self).items() if k not in ('lefts','rights','children')}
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


    def get_match_has(self,stem=x):

        return stem.has('lemma', self.lemma)

    def get_match_has_all(self,stem=None):

        if not stem:
            stem=x

        parent=self.get_match_has(stem)
        hass=[parent]
        for child in self.children:
            child_hma=child.get_match_has_all(stem=x.out('dep'))
            child_hma=[join_traversal(parent,hm) for hm in child_hma]
            hass+=child_hma

        return hass

    def get_match_as_subquery(self, stem):

        parent=stem.has('lemma',self.lemma)

        for child in self.children:
            parent=child.get_match_as_subquery(parent.out('dep'))
            parent=parent.in_('dep')

        return parent

    def get_query(self, g):

        subtree=list(self.subtree)
        filter_section=g.V().filter(self.get_match_as_subquery(x)).project(*[child.var for child in subtree])
        return self.get_query_projection(filter_section)

    def get_query_projection(self,stem):

        bys=self.get_match_has_all()
        for by in bys:
            stem.by(by)

        return stem

    @property
    def var(self):
        return f'{self.lemma}_{id(self)}'

    @property
    def root(self):
        return self.dep == 'ROOT'

    @classmethod
    def from_text(cls, text, nlp, dep=None):

        doc = nlp(text)
        token = list(doc.sents)[0].root
        self=cls.from_spacy(token)
        if dep:
            self.dep=dep
        return self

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
            children=[cls.from_spacy(c) for c in token.children],
            subtree_vars=[f'v{c.i}' for c in token.subtree]
        )


@attr.s
class Sentence:
    root = attr.ib()
    text=attr.ib()

    def make_vertex(self, g):
        token = g.addV('sentence')
        for key, value in attr.asdict(self).items():
            if key in ('root'):
                continue
            token.property(key, value)
        return token.next()

    def to_graph(self, g):
        self.vertex = self.make_vertex(g)
        root_vertex=self.root.to_graph(g)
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
    name=attr.ib()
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
            vertex_sentence=sentence.to_graph(g)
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
class Alternative(Element):

    children=attr.ib()

    def get_match_as_subquery(self, parent_var):


        subqueries = []
        for child in self.children:
            subqueries += child.get_match_as_subquery(parent_var)

        x.as_(self.var).coalesce(x.union(x.has('lemma', self.lemma), x.has('lemma', 'hat'))),

        parent = x.as_(parent_var).coalesce(x.out('dep')).has('lemma', self.lemma).as_(self.var)

        return subqueries
