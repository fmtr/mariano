from __future__ import annotations

import hashlib
import json
from collections import OrderedDict, Counter
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, field, fields
from enum import StrEnum

from mariano.labels import Dep, Edge, Label, Pos, Side, Tag, Take, Tense

import numpy as np
import pandas as pd
import spacy
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Order, Scope
from gremlin_python.structure.graph import Vertex
from tqdm import tqdm

nlp = spacy.load('en_core_web_sm')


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


@dataclass
class ElementGraph:

    def get_args(self, filter_out=frozenset()):
        # Filter before descending: tokens have a cyclic parent reference.
        def encode(value):
            if isinstance(value, ElementGraph):
                return value.get_args(filter_out)
            if isinstance(value, list):
                return [encode(item) for item in value]
            if isinstance(value, StrEnum):
                return value.value
            return value

        return {
            f.name: encode(getattr(self, f.name)) for f in fields(self)
            if filter_out.isdisjoint(f.metadata.get('tags', ()))
        }

    def make_vertex(self, g, **kwargs):

        # to graph
        token = g.add_v(type(self).__name__).as_(self.var)
        # token.next()
        # g.V(token).add_e('test').to_list()
        # g.V().add_e('test').to_list()
        # g.E('test').to_list()
        for key, value in self.get_args(filter_out={'structured', 'query'}).items():
            if value is not None:
                token.property(key, value)

        # for child in self.children:

        #    token.add_e(Edge.DEPENDENCY).from_(self.var).to(child.var).property(Edge.DEPENDENCY,child.dep)

        return token.next()

    def make_dep(self, g, parent, dep, child, **kwargs):
        dep = g.V(parent).add_e(dep.value)
        for key, value in kwargs.items():
            if value is not None:
                dep.property(key, value.value)
        dep = dep.to(x.V(child.id))
        return dep.next()

    def get_vertex_properties_graph(self, stem):

        for k, v in self.get_args(filter_out={'structured', 'query'}).items():
            if v:
                # v = self.get_vertex_alt(v)
                stem = stem.property(k, v)

        return stem

    def get_subquery_graph(self, stem):
        # query
        # stem = self.apply_rel(stem, drct, rel)
        stem = stem.add_v(type(self).__name__).as_(self.var)
        stem = self.get_vertex_properties_graph(stem)
        # stem.next()
        stem = self.get_subquery_children_graph(stem)

        for child in self.children:
            stem = stem.add_e(self.REL.value).from_(self.var).to(child.var)
            stem.to_list()
        return stem

    def get_subquery_children_graph(self, stem):
        # query
        for child in self.children:
            stem = child.get_subquery_graph(stem)

        return stem

    def to_graph_lazy(self, g):
        # query
        stem = self.get_subquery_graph(g)
        # stem = self.get_var_selects(stem)

        return stem


@dataclass
class ElementQuery:
    REL = None

    def apply_child_var_counts(self):

        counts = {}
        var_counts = {}
        for i, child in enumerate(self.subtree):
            child.parent = self
            counts.setdefault(repr(child.var_prefix), 0)
            counts[repr(child.var_prefix)] += 1
            var_counts[i] = counts[repr(child.var_prefix)]

        for i, child in enumerate(self.subtree):
            child.var_count = var_counts[i]

    def get_contents_children(self):
        # query
        return self.children

    def get_subtree(self):
        # query
        yield self
        for child in self.get_contents_children():
            yield from child.get_subtree()

    def get_vertex_alt(self, value):
        # query
        if isinstance(value, StrEnum):
            return value.value
        if isinstance(value, (str, int, float, P)):
            return value
        values = [self.get_vertex_alt(item) for item in value]
        if len(values) == 1:
            return values[0]
        return P.within(*values)

    def get_vertex_properties(self, stem):

        stem = stem.has_label(type(self).__name__)
        for k, v in self.get_args(filter_out={'structured', 'query'}).items():
            if v:
                v = self.get_vertex_alt(v)
                stem = stem.has(k, v)

        return stem

    def apply_rel(self, stem, drct, *rel):
        # query
        if not drct:
            return stem

        drct_op_map = {'out': 'in_v', 'in': 'out_v'}
        drct_op = drct_op_map[drct]
        drct = f'{drct}_e'

        # rel=self.get_vertex_alt(rel)
        rel = [r for r in rel if r]

        stem = getattr(stem, drct)()

        if rel:
            stem = stem.has_label(self.get_vertex_alt(rel))

        return self.apply_rel_seq_dep(stem, rel, drct_op)

    def apply_rel_seq_dep(self, stem, rel, drct_op):

        if Edge.SEQ not in rel and self.dep:
            stem = stem.has('type', self.get_vertex_alt(self.dep))
        return getattr(stem, drct_op)()

    def get_subquery(self, stem, drct, rel):
        # query
        stem = self.apply_rel(stem, drct, rel)
        stem = self.get_vertex_properties(stem).as_(self.var)
        stem = self.get_subquery_children(stem)
        return stem

    def get_subquery_children(self, stem):
        # query
        for child in self.children:
            stem = child.get_subquery(stem, 'out', self.REL)
            stem = stem.select(self.var)

        return stem

    def get_query(self, g):
        # query
        return self.get_subquery(g.V(), None, None)

    def get_results(self, g):
        # query
        return tqdm(self.get_query(g).path().to_list(), unit='result', desc='Querying')

    def get_results_vertices(self, g):

        paths = list(self.get_results(g))
        if type(paths) is not list:
            paths = [paths]

        results = []
        for path in paths:
            result = {c.var: None for c in self.subtree}
            for labels, object in zip(path.labels, path.objects):
                for label in labels:
                    if object:
                        result[label] = object
            results.append(result)

        return results

    def get_results_vms(self, g):
        # query
        results_test = []
        paths = list(self.get_results(g))
        if type(paths) is not list:
            paths = [paths]

        for path in paths:
            result = {c.var: None for c in self.subtree}
            for labels, object in zip(path.labels, path.objects):
                for label in labels:
                    if object:
                        result[label] = object

            result_test = {}

            for k, v in result.items():
                if not v:
                    vm = {}
                else:
                    vm = g.V(v).value_map().to_list()[0]
                vm = {k: v[0] for k, v in vm.items()}
                result_test[k] = vm
            results_test.append(result_test)

        return results_test

    def get_results_objects(self, g):

        return [
            {
                k:
                    CLASS_NAMES[v.label].from_vertex(v, g)
                for k, v in result.items()
                if v
            }
            for result in self.get_results_vertices(g)
        ]

    def get_results_cols(self, g, *, rank=False):
        """

        Project named captures into columns. Experimental similarity ranking
        requires a model with static vocabulary vectors.

        """

        col_names = list(OrderedDict.fromkeys([child.name for child in self.subtree if child.name]))
        objs_query = {child.var: child for child in self.subtree}

        if rank:
            vectors_query = {child.var: child.get_vector() for child in self.subtree}

        rows = []
        sims = []

        for result in tqdm(self.get_results_objects(g), desc='Processing Results', unit='row'):

            row = {name: np.nan for name in col_names if name}
            for var, obj_result in result.items():
                obj_query = objs_query.get(var)
                if obj_query and obj_query.name:
                    output = obj_query.output(obj_result)
                    row[obj_query.name] = output
            rows.append(row)

            if not rank:
                continue
            vectors_result = {
                k: o.get_mismatch_vector(g, skip=result.values())
                for k, o in result.items()
            }
            sim = self.get_vectors_sim(vectors_query, vectors_result)
            sims.append(sim)

        df = pd.DataFrame(rows, columns=col_names)
        if not rank:
            return df
        df['sim'] = sims
        df = df.sort_values(by='sim', ascending=False)

        return df

    def get_vectors_sim(self, query, result):

        both_keys = [
            k for k in query.keys() & result.keys()
            if query[k] is not None and result[k] is not None
        ]

        vecs_query = np.asarray([query[k] for k in both_keys]).flatten()
        vecs_result = np.asarray([result[k] for k in both_keys]).flatten()

        dot_prod = np.dot(vecs_query, vecs_result)
        norm = np.linalg.norm(vecs_query) * np.linalg.norm(vecs_result)
        sim = dot_prod / norm
        return sim

    def get_results_test(self, g):
        # query
        results = self.get_results(g)

        if results and type(results[0]) is Vertex:
            return [g.V(v).value_map().to_list()[0].get('text', [None])[0] for v in results]

        results_test = []

        for result in results:
            result_test = {}

            for k, v in result.items():
                k = k.rsplit('_', 1)[0]
                if v:
                    vms = g.V(v).value_map().to_list()
                    text = vms[0].get('text', [None])[0]
                else:
                    text = ''
                result_test[k] = text
            results_test.append(result_test)

        return results_test

    def print(self, g, stream=print):
        # query
        stream(to_python(self.get_query(g)))

    @property
    def var_prefix(self):
        # query
        return f'*{type(self).__name__}*'

    @property
    def var_suffix(self):
        # query
        return self.var_count

    @property
    def var(self):
        # query
        return f'{self.var_prefix}_{str(self.var_suffix).zfill(2)}'

    def __neg__(self):
        # query
        return Not(item=self)

    def __matmul__(self, other):
        # query
        self.name = other
        return self


# to_meta('structured') = {'structured': True}

def as_tags(*keys):
    return {'tags': set(keys)}


type Match[T] = T | list[T] | P | None


@dataclass
class Token(ElementQuery, ElementGraph):
    REL = Edge.DEPENDENCY
    LABELS = dict(pos=Pos, tag=Tag, dep=Dep, laterality=Side, tense=Tense)
    TENSES = {
        Tag.VB: Tense.PRESENT, Tag.VBD: Tense.PAST, Tag.VBG: Tense.PRESENT,
        Tag.VBN: Tense.PAST, Tag.VBP: Tense.PRESENT, Tag.VBZ: Tense.PRESENT,
    }

    lemma: Match[str] = None
    text: Match[str] = None
    pos: Match[Pos] = None
    tag: Match[Tag] = None
    text_with_ws: str | None = None
    dep: Match[Dep] = None
    index_char: int = 0
    index_word: int = 0
    text_lower: Match[str] = None
    text_len: int | None = None
    text_phrase: str | None = None
    text_phrase_len: int | None = None
    start: int | None = None
    end: int | None = None
    index_from: int | None = None
    tense: Match[Tense] = None
    negated: bool | None = None
    laterality: Side | None = None
    parent: ElementQuery | None = field(
        default=None, metadata=as_tags('structured', 'regressive'), compare=False, repr=False,
    )
    children: list[Token] = field(default_factory=list, metadata=as_tags('structured'))

    # q only. (so will never be involved in to_graph)
    name: str | None = field(default=None, metadata=as_tags('structured', 'query'))
    output: Callable = field(default=lambda t: t.text, metadata=as_tags('structured', 'query'))

    # g only. don't write to graph.
    vertex: Vertex | None = field(default=None, metadata=as_tags('structured'))

    # def output(self, token):
    #   return f'{token.text} from Token object'

    def child_order_values(self):
        return self.index_word or 0

    def __post_init__(self):

        for key, enum in self.LABELS.items():
            value = getattr(self, key)
            if isinstance(value, list):
                setattr(self, key, [enum(item) for item in value])
            elif type(value) is str:
                setattr(self, key, enum(value))

        self.children = sorted(self.children, key=lambda c: c.child_order_values())
        self.subtree = sorted(self.get_subtree(), key=lambda c: c.child_order_values())

        self.apply_child_var_counts()
        self.init_phrases()

    def init_phrases(self):

        self.text_phrase = self.text_phrase or ''.join(
            child.text_with_ws or '' for child in self.subtree
        ).strip()

        self.text_phrase_len = self.text_phrase_len or len(self.text_phrase)

    def to_graph(self, g):

        self.vertex = self.make_vertex(g)
        self.to_graph_children(g)
        self.to_graph_seq(g)

        return self.vertex

    def to_graph_children(self, g):
        for child in self.children:
            vertex_child = child.to_graph(g)
            dep = self.make_dep(
                g,
                self.vertex,
                self.REL,
                vertex_child,
                lat=child.laterality,
                type=child.dep
            )

    def to_graph_seq(self, g):

        if self.root:
            for ca in self.subtree:
                for cb in self.subtree:
                    if cb.index_word <= ca.index_word:
                        continue
                    if ca.index_word == cb.index_word - 1:
                        self.make_dep(g, ca.vertex, Edge.SEQ, cb.vertex)

    @property
    def root(self):
        return self.dep == Dep.ROOT

    @property
    def var_prefix(self):
        # query
        prefix = self.text or self.lemma or self.tag or self.pos or self.dep
        if isinstance(prefix, list):
            return repr([str(value) for value in prefix])
        return str(prefix or f'*{type(self).__name__}*')

    @classmethod
    def from_text(cls, text, nlp, dep=None):

        doc = nlp(text)
        token = list(doc.sents)[0].root
        self = cls.from_spacy(token)
        if dep:
            self.dep = dep
        return self

    @classmethod
    def from_spacy(cls, token, laterality=None):

        lefts = [cls.from_spacy(c, laterality=Side.LEFT) for c in token.lefts]
        rights = [cls.from_spacy(c, laterality=Side.RIGHT) for c in token.rights]
        children = lefts + rights

        return cls(
            pos=token.pos_,
            tag=token.tag_,
            lemma=token.lemma_.lower(),
            text=token.orth_,
            text_with_ws=token.text_with_ws,
            dep=token.dep_,
            index_char=token.idx,
            index_word=token.i,
            laterality=laterality,
            children=children,
            tense=cls.TENSES.get(token.tag_),
            negated=any(c.dep_ == Dep.NEG for c in token.children),
            text_lower=token.orth_.lower(),
            text_len=len(token.orth_),
            start=token.idx,
            end=token.idx + len(token.orth_),
            index_from=token.i - 1,

        )

    def to_dict(self):

        return self.get_args(filter_out={'regressive'})

    @classmethod
    def from_dict(cls, d):
        children = [cls.from_dict(c) for c in d.get('children', [])]
        return cls(**(d | {'children': children}))

    @classmethod
    def from_vertex(cls, v, g, recurse=False):

        value_map = g.V(v).value_map().next()
        value_map = {k: v[0] for k, v in value_map.items()}
        value_map['vertex'] = v

        if recurse:
            child_nodes = g.V(v).out(Edge.DEPENDENCY.value).to_list()
            children = [cls.from_vertex(cv, g, recurse=True) for cv in child_nodes]
            value_map['children'] = children

        return cls(**value_map)

    def get_mismatch_vector(self, g, skip={}):

        vector_pos = [pos.value for pos in (Pos.NOUN, Pos.PROPN, Pos.VERB, Pos.ADJ)]
        # skip={self.vertex}
        skip = [oc.vertex.id for oc in skip] or [self.vertex.id]
        # props=g.V(self.vertex.id).propertyMap().next()
        downstream = g.V(self.vertex.id).repeat(x.out(Edge.DEPENDENCY.value).has_id(P.without(skip))).emit()
        downstream = downstream.has('pos', P.within(vector_pos)).properties('text').to_list()
        texts = [self.text] + [vp.value for vp in downstream]
        vectors = np.asarray([nlp.vocab[text].vector for text in texts])
        return self.average_vector(vectors)

    def average_vector(self, vectors):

        return vectors.mean(axis=0)

    def get_vector(self):
        if self.text or self.lemma:
            return nlp.vocab[self.text or self.lemma].vector

    def inc_counter(self, counter):
        counter.update(['id'])
        return counter['id'] - 1

    def to_graphson(self, writer=print, counter=None, invs=None, parent_id=None):
        """
        {"id":0,"label":"lbl","outE":{"dep_":[{"id":1111,"inV":1}]}}
        {"id":1,"label":"lbl","inE":{ "dep_":[{"id":1222,"outV":0}]}}

        {"id":0,"label":"lbl","outE":{"dep_":[{"id":1111,"outV":1}]}}
        {"id":1,"label":"lbl","inE":{"dep_":[{"id":1222,"inV":0}]}}

        """
        if counter is None:
            counter = Counter()

        invs = invs or []

        vertex_id = self.inc_counter(counter)

        vertex_props = {
            k: [{'id': self.inc_counter(counter), 'value': v}]
            for k, v in
            self.get_args(filter_out={'regressive', 'structured'}).items()
            if v is not None
        }

        children_gs = []
        child_ids = [
            child.to_graphson(writer=children_gs.append, counter=counter, invs=None,
                              parent_id=vertex_id)
            for child in self.children
        ]

        if parent_id is not None:
            inv_edges = {Edge.DEPENDENCY:
                [
                    {'id': self.inc_counter(counter),
                     'outV': parent_id,
                     "properties": {'type': self.dep}
                     }
                ]
            }
        else:
            inv_edges = {Edge.DEPENDENCY:[]}

        edge_gs = {
            Edge.DEPENDENCY: [
                {'id': self.inc_counter(counter),
                 'inV': child_id,
                 "properties": {'type': child.dep}
                 }
                for child, child_id in zip(self.children, child_ids)
            ]
        }

        vertext_gs = {
            'id': vertex_id,
            'label': self.__class__.__name__,
            # 'outE': edge_gs,
            # 'inE': inv_edges,
            'properties': vertex_props
        }

        if edge_gs[Edge.DEPENDENCY]:
            vertext_gs['outE'] = edge_gs
        if inv_edges[Edge.DEPENDENCY]:
            vertext_gs['inE'] = inv_edges

        graphson_str = json.dumps(vertext_gs) + '\n'
        writer(graphson_str)

        for child_gs in children_gs:
            writer(child_gs)

        return vertext_gs['id']


@dataclass
class Identity(Token):
    def get_subquery(self, stem, drct, rel):
        return stem.identity()


@dataclass
class Sentence(ElementGraph, ElementQuery):
    REL = Edge.ROOT

    root: Token | None = field(default=None, metadata=as_tags('structured'))
    text: str | None = None
    index_document: int | None = None

    vertex: Vertex | None = field(default=None, metadata=as_tags('structured'))
    name: str | None = field(default=None, metadata=as_tags('structured', 'query'))
    output: Callable = field(default=lambda t: t.text, metadata=as_tags('structured', 'query'))

    def child_order_values(self):
        return self.index_document or 0

    def __post_init__(self):

        self.children = []
        if self.root:
            self.children += [self.root]
        self.subtree = list(self.get_subtree())
        self.apply_child_var_counts()

    def to_graph(self, g):
        self.vertex = self.make_vertex(g)
        root_vertex = self.root.to_graph(g)
        dep = self.make_dep(g, self.vertex, self.REL, root_vertex)
        return self.vertex

    def apply_rel_seq_dep(self, stem, rel, drct_op):

        return getattr(stem, drct_op)()

    @classmethod
    def from_spacy(cls, sentence):
        return cls(
            root=Token.from_spacy(sentence.root),
            text=sentence.text
        )

    @classmethod
    def from_vertex(cls, v, g, recurse=True):

        value_map = g.V(v).value_map().next()
        value_map = {k: v[0] for k, v in value_map.items()}
        value_map['vertex'] = v

        if recurse:
            root_vertex = g.V(v).out(Edge.ROOT.value).next()
            root = CLASS_NAMES[root_vertex.label].from_vertex(root_vertex, g)
            value_map['root'] = root

        return cls(**value_map)

    def get_mismatch_vector(self, g, skip={}):
        return

    def get_vector(self):
        return


@dataclass
class Document(ElementGraph, ElementQuery):
    REL = Edge.SENTENCE

    name: str | None = None
    sentences: list[Sentence | Container] = field(default_factory=list, metadata=as_tags('structured'))

    def child_order_values(self):
        return self.name or 0

    def __post_init__(self):
        self.children = self.sentences
        self.subtree = list(self.get_subtree())
        self.apply_child_var_counts()

        for i, sentence in enumerate(self.children):
            sentence.index_document = i

    def to_graph(self, g):
        self.vertex = self.make_vertex(g)
        for sentence in self.sentences:
            vertex_sentence = sentence.to_graph(g)
            dep = self.make_dep(g, self.vertex, self.REL, vertex_sentence)
        for sa, sb in zip(self.sentences, self.sentences[1:]):
            self.make_dep(g, sa.vertex, Edge.SEQ, sb.vertex)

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


@dataclass
class Container(Token):
    _LONGEST_MAP = {Take.LONGEST: 'text_phrase_len', Take.LONGEST_HEAD: 'text_len'}

    _operator = 'union'
    take = None

    def init_phrases(self):
        pass

    def get_contents_children(self):
        return self.contents + self.children

    @property
    def var_prefix(self):
        children = '_'.join(c.var_prefix for c in self.contents + self.children)
        return f'{type(self).__name__}({children})'

    def get_operator(self, stem):
        return getattr(stem, self._operator)

    def get_select(self, stem):
        if self.take in self._LONGEST_MAP:
            prop = self._LONGEST_MAP[self.take]
            return stem.select(Pop.all_, f'{self.var}_opt') \
                .order(Scope.local).by(prop, Order.desc).limit(Scope.local, 1)
        elif self.take == Take.FIRST:
            return stem.select(Pop.first, f'{self.var}_opt')
        elif self.take == Take.LAST:
            return stem.select(Pop.last, f'{self.var}_opt')

    def get_subquery(self, stem, drct, rel):
        contents = [content.get_subquery(x, drct, rel) for content in self.contents]
        stem = self.get_operator(stem)(*contents).as_(self.var)
        stem = stem.select(self.var)
        stem = self.get_subquery_children(stem)
        return stem


@dataclass
class ContainerSingleton(Container):
    item: Token = field(kw_only=True)

    def __post_init__(self):
        self.contents = [self.item]
        super().__post_init__()


@dataclass
class ContainerMultiple(Container):
    contents: list[ElementQuery] = field(default_factory=list)


@dataclass
class Not(ContainerSingleton):
    _operator = 'not_'


@dataclass
class Optional(ContainerSingleton):
    _operator = 'optional'


@dataclass
class Repeat(ContainerSingleton):
    _operator = 'repeat'

    limit: int | None = None
    take: Take = Take.FIRST

    def get_subquery(self, stem, drct, rel):
        item = self.item.get_subquery(x, drct, rel).as_(f'{self.var}_opt')
        stem = self.get_operator(stem)(item)
        if self.limit:
            stem = stem.times(self.limit)
        stem = stem.emit()
        stem = stem.as_(self.var)
        stem = self.get_select(stem).as_(self.item.var).select(self.var)
        stem = self.get_subquery_children(stem)

        return stem


@dataclass
class Union(ContainerMultiple):
    _operator = 'union'


@dataclass
class Alternative(ContainerMultiple):
    take: Take = Take.FIRST

    def get_subquery(self, stem, drct, rel):
        stem = stem.as_(self.var)

        for content in self.contents:
            subquery = content.get_subquery(x, drct, rel)
            subquery = subquery.as_(f'{self.var}_opt')
            stem = stem.optional(subquery)
            stem = stem.select(self.var)

        stem = self.get_select(stem)
        # A local limit keeps the winning vertex in a list on TinkerPop 3.8.
        if self.take in self._LONGEST_MAP:
            stem = stem.unfold()
        stem = stem.as_(self.var)
        stem = self.get_subquery_children(stem)
        return stem


@dataclass
class Phrase(ContainerMultiple):
    head: Token | None = None

    def get_head_index(self):

        head_index = 0
        for i, content in enumerate(self.contents):
            if content is self.head:
                return i

        return head_index

    def get_subquery_lat(self, stem, contents, drct, head):

        if contents:
            for content in contents:
                stem = content.get_subquery(stem, drct, Edge.SEQ)
            stem = stem.select(head.var)
        return stem

    def get_subquery(self, stem, drct, rel):

        head_index = self.get_head_index()
        head = self.contents[head_index]

        stem = self.apply_rel(stem, drct, rel)
        stem = head.get_vertex_properties(stem).as_(head.var)

        lefts = self.contents[:head_index][::-1]
        stem = self.get_subquery_lat(stem, lefts, 'in', head)
        rights = self.contents[head_index + 1:]
        stem = self.get_subquery_lat(stem, rights, 'out', head)

        return stem.as_(self.var)


CLASS_NAMES = {
    Label.TOKEN: Token,
    Label.SENTENCE: Sentence,
    Label.DOCUMENT: Document
}
