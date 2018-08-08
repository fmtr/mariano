import attr
from gremlin_python.process.graph_traversal import __ as x, GraphTraversal
from gremlin_python.structure.graph import Vertex
from gremlin_python.process.traversal import Bytecode, P, T
from copy import deepcopy
import hashlib
from tools import to_python, flatten_instructions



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

    def get_subtree(self):

        yield self
        for child in self.children:
            yield from child.get_subtree()

    def get_vertex_alt(self, value):

        if type(value) in {str, int, float, P}:
            return value
        else:
            if len(value) == 1:
                return value[0]
            else:
                return P.within(*value)

    def get_vertex_properties(self, stem):

        as_dict = attr.asdict(self)
        keys = 'orth', 'lemma', 'tag', 'pos', 'dep'
        as_dict = {k: v for k, v in as_dict.items() if v and k in keys}
        for k, v in as_dict.items():
            v = self.get_vertex_alt(v)
            stem = stem.has(k, v)

        return stem

    def get_last_instruction(self,stem):

        if stem == x:
            return None

        ins = list(flatten_instructions(stem))

        if ins[-1] == 'V':
            return None
        else:
            return ins[-2:]

    def get_stem_new(self, stem):

        ins=self.get_last_instruction(stem)

        if not ins:
            return x

        drct,rel=ins
        if drct in {'in', 'out'}:
            if drct == 'in':
                return x#.in_(rel)
            elif drct == 'out':
                return x#.out(rel)

        raise TypeError('No matching stem')

    def apply_rel(self,stem,drct,*rel):

        if not drct:
            return stem

        if drct=='in':
            drct='in_'

        return getattr(stem,drct)(*rel)

    def get_subquery(self, stem, drct, rel):

        stem=self.apply_rel(stem,drct,rel)
        #new_stem=self.get_stem_new(stem)

        #if not root:
        #    stem = stem.out(rel)

        parent = self.get_vertex_properties(stem).as_(self.var)

        for child in self.children:
            parent = child.get_subquery(parent, 'out', 'dep')
            parent=parent.select(self.var)
            #parent = parent.in_(rel)

        return parent

    def get_query(self, g):

        vars = []
        for child in self.subtree:
            vars += [
                child.var,
                # child.var+'_desc'
            ]

        filter_section = self.get_subquery(g.V(), None, None)

        for var in vars:
            parent = filter_section.choose(x.select(var), x.select(var),
                                           x.constant([]).as_(var))
        parent = parent.select(*vars)

        return parent

    def get_results(self, g):

        return self.get_query(g).toList()

    def get_results_test(self, g):

        results = self.get_results(g)

        if results and type(results[0]) is Vertex:
            return [g.V(v).valueMap().toList()[0].get('orth', [None])[0] for v in results]

        results_test = []

        for result in results:
            result_test = {}

            for k, v in result.items():
                k = k.rsplit('_', 1)[0]
                if v:
                    vms = g.V(v).valueMap().toList()
                    orth = vms[0].get('orth', [None])[0]
                else:
                    orth = ''
                result_test[k] = orth
            results_test.append(result_test)

        return results_test

    def print(self, g, stream=print):
        stream(to_python(self.get_query(g)))

    @property
    def var_prefix(self):
        return self.orth or self.lemma or self.tag or self.pos or self.dep or f'*{type(self).__name__}*'

    @property
    def var(self):
        return f'{self.var_prefix}_{get_hash(str(id(self)))[:10]}'


@attr.s
class Token(Element):
    pos = attr.ib(default=None)
    tag = attr.ib(default=None)
    # lemma = attr.ib(factory=set, converter=lambda s: {s} if type(s) is not set else s)
    lemma = attr.ib(default=None)

    orth = attr.ib(default=None)
    text_with_ws = attr.ib(default=None)
    dep = attr.ib(default=None)
    index_c = attr.ib(default=0)
    index_w = attr.ib(default=0)
    lefts = attr.ib(factory=list)
    rights = attr.ib(factory=list)
    children = attr.ib(factory=list)

    orth_phrase = attr.ib(default=None)
    orth_phrase_len = attr.ib(default=None)
    start = attr.ib(default=None)
    end = attr.ib(default=None)
    index_from = attr.ib(default=None)

    def __attrs_post_init__(self):

        if not self.text_with_ws:
            self.text_with_ws = f'{self.orth} '

        if self.lefts + self.rights and not self.children:
            self.children = sorted(self.lefts + self.rights, key=lambda c: c.index_w)
        self.subtree = sorted(self.get_subtree(), key=lambda c: c.index_w)

        self.orth_phrase = ''.join(
            child.text_with_ws for child in self.subtree
        ).strip()

        self.orth_phrase_len = len(self.orth_phrase),
        self.start = self.index_c,
        self.end = self.index_c + len(self.orth or ''),
        self.index_from = self.index_w - 1,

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
            vertex_children[child.index_w] = vertex_child
            dep = make_dep(g, self.vertex, 'dep', vertex_child, lat=lat)

        if self.root:
            for ca in self.subtree:
                for cb in self.subtree:
                    if cb.index_w <= ca.index_w:
                        continue
                    if ca.index_w == cb.index_w - 1:
                        print(ca.orth, ca.index_w, cb.orth, cb.index_w)
                        make_dep(g, ca.vertex, 'seq', cb.vertex)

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

        return cls(
            pos=token.pos_,
            tag=token.tag_,
            lemma=token.lemma_,
            orth=token.orth_,
            text_with_ws=token.text_with_ws,
            dep=token.dep_,
            index_c=token.idx,
            index_w=token.i,
            lefts=[cls.from_spacy(c) for c in token.lefts],
            rights=[cls.from_spacy(c) for c in token.rights],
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
class Container(Token):
    _operator = 'union'

    # @property
    # def var_prefix(self):
    #     children= '_'.join(c.var_prefix for c in self.children)
    #     return f'{type(self).__name__}({children})'

    @property
    def var_prefix(self):
        return '_'.join(c.var_prefix for c in self.children)

    def get_operator(self, stem):
        return getattr(stem, self._operator)

    def get_subquery(self, stem, drct,rel):

        children = [child.get_subquery(x,drct,rel) for child in self.children]
        parent = self.get_operator(stem)(*children).as_(self.var)

        return parent.select(self.var)


@attr.s
class Not(Container):
    _operator = 'not_'

    @property
    def var_prefix(self):
        children = '_'.join(c.var_prefix for c in self.children)
        return f'{type(self).__name__}({children})'


@attr.s
class Union(Container):
    _operator = 'union'


class Alternative(Union):

    def get_subquery(self, stem, drct,rel):

        stem=stem.as_(self.var)

        for child in self.children:
            child_trav=child.get_subquery(x,drct,rel)
            stem=stem.optional(child_trav)
            stem=stem.select(self.var)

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


@attr.s
class Phrase(Container):
    head = attr.ib(default=None)

    def get_head_index(self):

        head_index = 0
        for i, child in enumerate(self.children):
            if child is self.head:
                head_index = i

        return head_index

    def get_subquery(self, stem,drct,rel):


        head_index = self.get_head_index()
        head = self.children[head_index]

        stem=self.apply_rel(stem,drct,rel)


        stem = head.get_vertex_properties(stem).as_(head.var)

        lefts = self.children[:head_index][::-1]
        if lefts:
            for child in self.children[:head_index][::-1]:
                stem = child.get_subquery(stem,'in','seq')
            stem = stem.select(head.var)

        rights = self.children[head_index + 1:]
        if rights:
            for child in rights:
                stem = child.get_subquery(stem,'out','seq')
            stem = stem.select(head.var)

        return stem.as_(self.var)
