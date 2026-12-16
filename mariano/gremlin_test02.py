from itertools import chain

from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import GraphTraversal, GraphTraversalSource
from gremlin_python.process.traversal import Bytecode, P, T
from gremlin_python.structure.graph import Graph, Vertex
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.statics import load_statics
import en_core_web_lg


load_statics(globals())

graph = Graph()
traversal = graph.traversal()
g = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))

nlp = en_core_web_lg.load()

g.V().drop().toList()


def get_root(doc):
    return list(doc.sents)[0].root


def get_search_term(string):
    return get_root(nlp(string))


def make_token(**kwargs):
    token = g.addV('token')
    for key, value in kwargs.items():
        token.property(key, value)
    return token.next()


def make_dep(parent, dep, child, **kwargs):
    dep = g.V(parent).addE(dep)
    for key, value in kwargs.items():
        dep.property(key, value)
    dep = dep.to(g.V(child))
    return dep.next()


def to_graph(token):
    vertex = make_token(
        pos=token.pos_,
        lemma=token.lemma_,
        text=token.orth_,
        dep=token.dep_,
        text_phrase=''.join(child.text_with_ws for child in token.get_subtree).strip(),
        start=token.idx,
        end=token.idx+len(token.orth_),
        index=token.i,
        index_from=token.i-1
    )

    children_lat = chain(
        (['left', child] for child in token.lefts),
        (['right', child] for child in token.rights),
    )

    vertex_children={}
    for lat, child in children_lat:
        vertex_child = to_graph(child)
        vertex_children[child.i]=vertex_child
        dep = make_dep(vertex, 'dep', vertex_child, lat=lat)

    for i1,v1 in vertex_children.items():
        for i2,v2 in vertex_children.items():
            if i1==i2-1:
                make_dep(v1, 'seq', v2, lat=lat)

    return vertex

#LONG_SENT="I hope that a study of very long sentences will arm you with strategies that are almost as diverse as the sentences themselves, such as: starting each clause with the same word, tilting with dependent clauses toward a revelation at the end, padding with parentheticals, showing great latitude toward standard punctuation, rabbit-trailing away from the initial subject, encapsulating an entire life, and lastly, as this sentence is, celebrating the list."
LONG_SENT="Peter madly loved Mary but before long found himself bored with her and even thought she smelled"
SHORT_SENT="Peter madly loves thin Jane"
doc = nlp(LONG_SENT)
root = get_root(doc)
nlp.vocab[root.orth_].vector
root_vertex = to_graph(root)


def get_child(dep=None, lemma=None, root=False, store=None):
    if root:
        child = g.V().hasLabel('token')
    else:
        child = x.out('dep')

    if dep:
        child = child.has('dep', dep)
    if lemma:
        child = child.has('lemma', lemma)

    if store:
        child = child.aggregate(store)

    return child


def get_lookahead(token,prefix_out=False):

    if prefix_out:
        stem=x.out('dep')
    else:
        stem=x

    children=[get_lookahead(child,prefix_out=True) for child in token.children]
    self=stem.has('lemma', token.lemma_)
    if children:
        self=self._and(*children)
    return self

def build_full_trav(token):
    root = token.dep_ == 'ROOT'
    var_name = 'root' if root else f'v{token.i}'
    var_names = [f'v{child.i}' for child in token.get_subtree if child.dep_ != 'ROOT'] + ['root']

    children = [
        get_lookahead(child) for child in token.children
        #x.has('lemma', child.lemma_) for child in token.children
        # x.has('lemma', 'jane'),
    ]

    not_children = x.out('dep').where(
        x.not_(
            x.or_(
                *children
            )
        )
    ) if children else x.out('dep')

    and_children = [
        get_lookahead(child,prefix_out=True) for child in token.children
        #x.out('dep').has('lemma', child.lemma_) for child in token.children
    ]

    if root:
        stem = g.V().hasLabel('token')
    else:
        stem = x.out('dep')


    self_self_union=[x.identity()]
    #if children:
    self_self_union.append(x.repeat(not_children).emit().dedup())

    self_part_u1 = x.union(
        *self_self_union
    ).sideEffect(x.valueMap().aggregate(var_name))

    self_union_child_and=x.and_(
        *and_children
    )

    self_union=[self_part_u1]
    if children:
        self_union.append(self_union_child_and)

    self_part = stem.has('lemma', token.lemma_).union(
        *self_union

    )

    child_part = x.union(
        # x.identity(),
        # x.out('dep').has('lemma', 'peter').sideEffect(x.valueMap().aggregate('v0')),

        #x.out('dep').has('lemma', 'peter').sideEffect(x.valueMap().aggregate('v0')),
        #x.out('dep').has('lemma', 'jane').sideEffect(x.valueMap().aggregate('v1'))
        *[build_full_trav(child) for child in token.children]
    )

    if root:
        child_part = child_part.fold().select(*var_names)

    trav=self_part
    if children:
        trav = self_part.union(child_part)

    if root and not children:
        trav=trav.select(*var_names)

    return trav

#'Peter loves Jane'
search_term = get_search_term('Peter loved fat Brian')
trav = build_full_trav(search_term)
results = trav.toList()
print(results)

#results_gold = "[{'v0': [{'lemma': ['peter'], 'text_phrase': ['Peter'], 'text': ['Peter'], 'pos': ['PROPN'], 'dep': ['nsubj']}], 'v1': [{'lemma': ['jane'], 'text_phrase': ['thin Jane'], 'text': ['Jane'], 'pos': ['PROPN'], 'dep': ['dobj']}], 'root': [{'lemma': ['love'], 'text_phrase': ['Peter madly loves thin Jane'], 'text': ['loves'], 'pos': ['VERB'], 'dep': ['ROOT']}, {'lemma': ['madly'], 'text_phrase': ['madly'], 'text': ['madly'], 'pos': ['ADV'], 'dep': ['advmod']}]}]"
#assert results_gold == repr(results)
import numpy as np

search_term_vecs=[]
found_term_vecs=[]
for child in search_term.get_subtree:
    found_word_list=results[0][f'v{child.i}' if child.dep_!="ROOT" else "root"]
    lemmas=[found_word['lemma'][0] for found_word in found_word_list ]
    vector=np.asarray([nlp.vocab[word].vector for word in lemmas]).mean(axis=0)

    search_term_vecs.append(nlp.vocab[child.lemma_].vector)
    found_term_vecs.append(vector)

    print(child, vector)
search_term_vecs=np.asarray(search_term_vecs)
found_term_vecs=np.asarray(found_term_vecs)

for sv,fv in zip(search_term_vecs,found_term_vecs):
    sim=np.dot(sv, fv) / (np.linalg.norm(sv) * np.linalg.norm(fv))
    print(sim)

stvf=search_term_vecs.flatten()
ftvf=found_term_vecs.flatten()
sim=np.dot(stvf, ftvf) / (np.linalg.norm(stvf) * np.linalg.norm(ftvf))
print(sim)

#pairs=g.V().out('dep').property('index_word').as_('a').repeat(x.out('dep')).emit().property('index_word').as_('b').valueMap().select('a','b').toList()