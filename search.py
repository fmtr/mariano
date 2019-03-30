import hashlib
import json
# from graph import nlp
from collections import OrderedDict, Counter
from copy import deepcopy

import attr
# from tools import to_python, flatten_instructions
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


@attr.s
class ElementGraph:

    def get_args(self, filter_out=set()):

        def filter(c, k):
            return not filter_out & c.metadata.get('tags', set())

        return attr.asdict(self, filter=filter)

    def make_vertex(self, g, **kwargs):

        if type(self) is Token:
            return self.get_subquery()

        # to graph
        token = g.addV(type(self).__name__).as_(self.var)
        # token.next()
        # g.V(token).addE('test').toList()
        # g.V().addE('test').toList()
        # g.E('test').toList()
        for key, value in self.get_args(filter_out={'structured', 'query'}).items():
            if value is not None:
                token.property(key, value)

        # for child in self.children:

        #    token.addE('dep_').from_(self.var).to(child.var).property('dep_',child.dep)

        return token.next()

    def make_dep(self, g, parent, dep, child, **kwargs):
        dep = g.V(parent).addE(dep)
        # dep=
        # dep.next()
        for key, value in kwargs.items():
            if value is not None:
                dep.property(key, value)
        dep = dep.to(g.V(child))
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
        stem = stem.addV(type(self).__name__).as_(self.var)
        stem = self.get_vertex_properties_graph(stem)
        # stem.next()
        stem = self.get_subquery_children_graph(stem)

        for child in self.children:
            stem = stem.addE('dependency').from_(self.var).to(child.var)
            stem.toList()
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


@attr.s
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
        if type(value) in {str, int, float, P, bool}:
            return value
        else:
            if len(value) == 1:
                return value[0]
            else:
                return P.within(*value)

    def get_vertex_properties(self, stem):

        stem = stem.hasLabel(type(self).__name__)
        for k, v in self.get_args(filter_out={'structured', 'query'}).items():
            if v:
                v = self.get_vertex_alt(v)
                stem = stem.has(k, v)

        return stem

    def apply_rel(self, stem, drct, *rel):
        # query
        if not drct:
            return stem

        # if drct == 'in':
        #    drct = 'in_'

        drct_op_map = {'out': 'in', 'in': 'out'}
        drct_op = f'{drct_op_map[drct]}V'
        drct = f'{drct}E'

        # rel=self.get_vertex_alt(rel)
        rel = [r for r in rel if r]

        stem = getattr(stem, drct)()

        if rel:
            stem = stem.hasLabel(self.get_vertex_alt(rel))

        return self.apply_rel_seq_dep(stem, rel, drct_op)

    def apply_rel_seq_dep(self, stem, rel, drct_op):

        if 'seq' in rel:
            if self.dep:
                stem = getattr(stem, drct_op)().has('dep_', self.get_vertex_alt(self.dep))
            else:
                stem = getattr(stem, drct_op)()
        else:
            if self.dep:
                stem = stem.has('type', self.get_vertex_alt(self.dep))
                stem = getattr(stem, drct_op)()
            else:
                stem = getattr(stem, drct_op)()

        return stem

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
        stem = self.get_subquery_graph(g.V())
        # stem = self.get_var_selects(stem)

        return stem

    def get_results(self, g):
        # query
        return tqdm(self.get_query(g).path().toList(), unit='result', desc='Querying')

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
                    vm = g.V(v).valueMap().toList()[0]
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

    def get_results_cols(self, g):

        col_names = list(OrderedDict.fromkeys([child.name for child in self.subtree if child.name]))
        objs_query = {child.var: child for child in self.subtree}

        vectors_query = {
            child.var: child.get_vector()
            for child in self.subtree
        }

        # results = self.get_results_objects(g)

        rows = []
        sims = []

        for result in tqdm(self.get_results_objects(g), desc='Processing Results', unit='row'):

            row = {name: pd.np.nan for name in col_names if name}
            for var, obj_result in result.items():
                obj_query = objs_query.get(var)
                if obj_query and obj_query.name:
                    output = obj_query.output(obj_result)
                    row[obj_query.name] = output
            rows.append(row)

            vectors_result = {
                k: o.get_mismatch_vector(g, skip=result.values())
                for k, o in result.items()
            }
            sim = self.get_vectors_sim(vectors_query, vectors_result)
            sims.append(sim)

        if not rows:
            return pd.DataFrame(columns=col_names + ['sim'])

        df = pd.DataFrame(rows)
        df['sim'] = sims
        df = df.sort_values(by='sim', ascending=False)

        return df

    def get_vectors_sim(self, query, result):

        both_keys = [
            k for k in query.keys() & result.keys()
            if query[k] is not None and result[k] is not None
        ]

        vecs_query = pd.np.asarray([query[k] for k in both_keys]).flatten()
        vecs_result = pd.np.asarray([result[k] for k in both_keys]).flatten()

        dot_prod = pd.np.dot(vecs_query, vecs_result)
        norm = pd.np.linalg.norm(vecs_query) * pd.np.linalg.norm(vecs_result)
        sim = dot_prod / norm
        return sim

    def get_results_test(self, g):
        # query
        results = self.get_results(g)

        if results and type(results[0]) is Vertex:
            return [g.V(v).valueMap().toList()[0].get('text', [None])[0] for v in results]

        results_test = []

        for result in results:
            result_test = {}

            for k, v in result.items():
                k = k.rsplit('_', 1)[0]
                if v:
                    vms = g.V(v).valueMap().toList()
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


@attr.s
class Token(ElementQuery, ElementGraph):
    REL = 'dep_'
    TENSES = {
        'VB': 'present', 'VBD': 'past', 'VBG': 'present', 'VBN': 'past', 'VBP': 'present',
        'VBZ': 'present'
    }

    tag_args = {}

    lemma = attr.ib(default=None)
    text = attr.ib(default=None)
    pos = attr.ib(default=None)
    tag = attr.ib(default=None)

    text_with_ws = attr.ib(default=None)
    dep = attr.ib(default=None)
    index_char = attr.ib(default=0)
    index_word = attr.ib(default=0)

    text_lower = attr.ib(default=None)
    text_len = attr.ib(default=None)
    text_phrase = attr.ib(default=None)
    text_phrase_len = attr.ib(default=None)
    start = attr.ib(default=None)
    end = attr.ib(default=None)
    index_from = attr.ib(default=None)
    tense = attr.ib(default=None)
    negated = attr.ib(default=None)
    laterality = attr.ib(default=None)

    # q+g: structured/regressive. don't write to vertex OR involve in to_dict, etc.
    parent = attr.ib(default=None, metadata=as_tags('structured', 'regressive'), cmp=False)
    # q+g: structured, but NOT regressive. so don't write to vertex.
    children = attr.ib(factory=list, metadata=as_tags('structured'))

    # q only. (so will never be involved in to_graph)
    name = attr.ib(default=None, metadata=as_tags('structured', 'query'))
    output = attr.ib(default=lambda t: t.text, metadata=as_tags('structured', 'query'))

    # g only. don't write to graph.
    vertex = attr.ib(default=None, metadata=as_tags('structured'))

    # def output(self, token):
    #   return f'{token.text} from Token object'

    def child_order_values(self):
        return self.index_word or 0

    def __attrs_post_init__(self):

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
                        self.make_dep(g, ca.vertex, 'seq', cb.vertex)

    def to_graph_conj_projection(self, g):

        pass
        # for ca in self.subtree:
        #     if not ca.parent:
        #         continue
        #     for cb in ca.subtree:
        #         if cb==ca:
        #             continue
        #         if cb.dep=='conj':
        #             self.make_dep(g, ca.parent.vertex, 'dep_cp',cb.vertex, type=ca.dep)

    @property
    def root(self):
        return self.dep == 'ROOT'

    @property
    def var_prefix(self):
        # query
        return (self.text or self.lemma or self.tag or self.pos or self.dep or
                f'*{type(self).__name__}*')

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

        lefts = [cls.from_spacy(c, laterality='left') for c in token.lefts]
        rights = [cls.from_spacy(c, laterality='right') for c in token.rights]
        children = lefts + rights

        return cls(
            pos=token.pos_,
            tag=token.tag_,
            lemma=token.lemma_,
            text=token.orth_,
            text_with_ws=token.text_with_ws,
            dep=token.dep_,
            index_char=token.idx,
            index_word=token.i,
            laterality=laterality,
            children=children,
            tense=cls.TENSES.get(token.tag_),
            negated=any(c.dep_ == 'neg' for c in token.children),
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
        d['children'] = [cls.from_dict(c) for c in d.get('children', [])]
        return cls(**d)

    @classmethod
    def from_vertex(cls, v, g, recurse=False):

        value_map = g.V(v).valueMap().next()
        value_map = {k: v[0] for k, v in value_map.items()}
        value_map['vertex'] = v

        if recurse:
            child_nodes = g.V(v).out('dep_').toList()
            children = [cls.from_vertex(cv, g) for cv in child_nodes]
            value_map['children'] = children

        return cls(**value_map)

    def get_mismatch_vector(self, g, skip={}):

        VECTOR_POSS = {'NOUN', 'PROPN', 'VERB', 'ADJ'}
        # skip={self.vertex}
        skip = [oc.vertex.id for oc in skip] or [self.vertex.id]
        # props=g.V(self.vertex.id).propertyMap().next()
        downstream = g.V(self.vertex.id).repeat(x.out('dep_').hasId(P.without(skip))).emit()
        downstream = downstream.has('pos', P.within(VECTOR_POSS)).properties('text').toList()
        texts = [self.text] + [vp.value for vp in downstream]
        vectors = pd.np.asarray([nlp.vocab[text].vector for text in texts])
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
            inv_edges = {'dep_':
                [
                    {'id': self.inc_counter(counter),
                     'outV': parent_id,
                     "properties": {'type': self.dep}
                     }
                ]
            }
        else:
            inv_edges = {'dep_':[]}

        edge_gs = {
            'dep_': [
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

        if edge_gs['dep_']:
            vertext_gs['outE'] = edge_gs
        if inv_edges['dep_']:
            vertext_gs['inE'] = inv_edges

        graphson_str = json.dumps(vertext_gs) + '\n'
        writer(graphson_str)

        for child_gs in children_gs:
            writer(child_gs)

        return vertext_gs['id']


@attr.s
class SynonymSet(ElementQuery):
    name = attr.ib()


@attr.s
class Synonym(Token):
    @classmethod
    def from_spacy(cls, token):
        return cls(
            pos=token.pos_,
            lemma=token.lemma_,
            dep=token.dep_ if token.dep_ != 'ROOT' else None,
            lefts=[cls.from_spacy(c) for c in token.lefts],
            rights=[cls.from_spacy(c) for c in token.rights],
        )

    def get_var_selects(self, stem):
        return stem

    def to_graph_seq(self, g):
        pass


@attr.s
class Identity(Token):
    def get_subquery(self, stem, drct, rel):
        return stem.identity()


@attr.s
class Sentence(ElementGraph, ElementQuery):
    REL = 'root'

    root = attr.ib(default=None, metadata=as_tags('structured'))
    text = attr.ib(default=None)
    index_document = attr.ib(default=None)

    vertex = attr.ib(default=None, metadata=as_tags('structured'))
    name = attr.ib(default=None, metadata=as_tags('structured', 'query'))
    output = attr.ib(default=lambda t: t.text, metadata=as_tags('structured', 'query'))

    def child_order_values(self):
        return self.index_document or 0

    def __attrs_post_init__(self):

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

        value_map = g.V(v).valueMap().next()
        value_map = {k: v[0] for k, v in value_map.items()}
        value_map['vertex'] = v

        if recurse:
            root_vertex = g.V(v).out('root').next()
            root = CLASS_NAMES[root_vertex.label].from_vertex(root_vertex, g)
            value_map['root'] = root

        return cls(**value_map)

    def get_mismatch_vector(self, g, skip={}):
        return

    def get_vector(self):
        return


@attr.s
class Document(ElementGraph, ElementQuery):
    REL = 'sentence'

    name = attr.ib(default=None)
    sentences = attr.ib(factory=list, metadata=as_tags('structured'))

    def child_order_values(self):
        return self.name or 0

    def __attrs_post_init__(self):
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
            self.make_dep(g, sa.vertex, 'seq', sb.vertex)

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
    FIRST = 'first'
    LAST = 'last'
    LONGEST = 'longest'
    LONGEST_HEAD = 'longest_head'
    _LONGEST_MAP = {LONGEST: 'text_phrase_len', LONGEST_HEAD: 'text_len'}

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
                .order(Scope.local).by(prop, Order.decr).limit(Scope.local, 1)
        elif self.take == self.FIRST:
            return stem.select(Pop.first, f'{self.var}_opt')
        elif self.take == self.LAST:
            return stem.select(Pop.last, f'{self.var}_opt')

    def get_subquery(self, stem, drct, rel):
        contents = [content.get_subquery(x, drct, rel) for content in self.contents]
        stem = self.get_operator(stem)(*contents).as_(self.var)
        stem = stem.select(self.var)
        stem = self.get_subquery_children(stem)
        return stem


@attr.s
class ContainerSingletonMixin:
    item = attr.ib()

    def __attrs_post_init__(self):
        self.contents = [self.item]
        Container.__attrs_post_init__(self)


@attr.s
class ContainerSingleton(ContainerSingletonMixin, Container):
    pass


@attr.s
class ContainerMultipleMixin:
    contents = attr.ib(factory=list)


@attr.s
class ContainerMultiple(ContainerMultipleMixin, Container):
    pass


@attr.s
class Not(ContainerSingleton):
    _operator = 'not_'


@attr.s
class Optional(ContainerSingleton):
    _operator = 'optional'


@attr.s
class Repeat(ContainerSingleton):
    _operator = 'repeat'

    limit = attr.ib(default=None)
    take = attr.ib(default=Container.FIRST)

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


@attr.s
class Union(ContainerMultiple):
    _operator = 'union'


@attr.s
class Alternative(ContainerMultiple):
    take = attr.ib(default=Container.FIRST)

    def get_subquery(self, stem, drct, rel):
        stem = stem.as_(self.var)

        for content in self.contents:
            subquery = content.get_subquery(x, drct, rel)
            subquery = subquery.as_(f'{self.var}_opt')
            stem = stem.optional(subquery)
            stem = stem.select(self.var)

        stem = self.get_select(stem)
        stem = stem.as_(self.var)
        stem = self.get_subquery_children(stem)
        return stem


@attr.s
class Phrase(ContainerMultiple):
    head = attr.ib(default=None)

    def get_head_index(self):

        head_index = 0
        for i, content in enumerate(self.contents):
            if content is self.head:
                return i

        return head_index

    def get_subquery_lat(self, stem, contents, drct, head):

        if contents:
            for content in contents:
                stem = content.get_subquery(stem, drct, 'seq')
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
    'Token': Token,
    'Sentence': Sentence,
    'Document': Document
}
