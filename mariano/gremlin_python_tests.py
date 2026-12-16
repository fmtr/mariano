from itertools import chain

from gremlin_python.driver.driver_remote_connection import DriverRemoteConnection
from gremlin_python.process.graph_traversal import GraphTraversal, GraphTraversalSource
from gremlin_python.process.traversal import Bytecode, P, T
from gremlin_python.structure.graph import Graph, Vertex
from gremlin_python.process.graph_traversal import __ as AnonymousTraversal
from gremlin_python.statics import load_statics

load_statics(globals())


class SocialTraversal(GraphTraversal):

    def knows(self, *names):
        if names:
            return self.out("knows").hasLabel("person").has("name", P.within(names))
        else:
            return self.out("knows").hasLabel("person")

    def youngestFriendsAge(self):
        return self.out("knows").hasLabel("person").values("age").min()

    def createdAtLeast(self, number):
        return self.outE("created").count().is_(P.gte(number))


class __(AnonymousTraversal):
    @staticmethod
    def knows(*args):
        return SocialTraversal(None, None, Bytecode()).knows(*args)

    @staticmethod
    def youngestFriendsAge(*args):
        return SocialTraversal(None, None, Bytecode()).youngestFriendsAge(*args)

    @staticmethod
    def createdAtLeast(*args):
        return SocialTraversal(None, None, Bytecode()).createdAtLeast(*args)


class SocialTraversalSource(GraphTraversalSource):

    def __init__(self, *args, **kwargs):
        super(SocialTraversalSource, self).__init__(*args, **kwargs)
        self.graph_traversal = SocialTraversal

    def persons(self, *args):
        traversal = self.get_graph_traversal()
        traversal.bytecode.add_step("V")
        traversal.bytecode.add_step("hasLabel", "person")

        if len(args) > 0:
            traversal.bytecode.add_step("has", "name", P.within(args))

        return traversal

    def tokens(self):
        traversal = self.get_graph_traversal()
        traversal.bytecode.add_step("V")
        traversal.bytecode.add_step("hasLabel", "token")

        return traversal


graph = Graph()
traversal = graph.traversal(SocialTraversalSource)
social = traversal.withRemote(DriverRemoteConnection('ws://localhost:8182/gremlin', 'g'))
# social.persons("marko").knows("josh").next()
# social.persons("marko").knows().toList()
# social.persons("marko").youngestFriendsAge().toList()
# social.persons().filter(__.createdAtLeast(2))
# social.persons("marko")

import en_core_web_sm

nlp = en_core_web_sm.load()


def get_search_term(string):
    return list(nlp(string).sents)[0].root


def get_root(doc):
    return list(doc.sents)[0].root


def make_token(**kwargs):
    token = social.addV('token')
    for key, value in kwargs.items():
        token.property(key, value)
    return token.next()


def make_vector(token, **kwargs):
    token_data = social.addV('token_data')
    token_data.property('vector', token.vector.tolist())
    token_data.property('lemma', token.lemma_)
    for key, value in kwargs.items():
        token_data.property(key, value)
    return token_data.next()


def make_dep(parent, dep, child, **kwargs):
    dep = g.V(parent).addE(dep)
    for key, value in kwargs.items():
        dep.property(key, value)
    dep = dep.to(g.V(child))
    return dep.next()


# doc = nlp("I hope that a study of very long sentences will arm you with strategies that are almost as diverse as the sentences themselves, such as: starting each clause with the same word, tilting with dependent clauses toward a revelation at the end, padding with parentheticals, showing great latitude toward standard punctuation, rabbit-trailing away from the initial subject, encapsulating an entire life, and lastly, as this sentence is, celebrating the list.")
doc = nlp("Peter madly loves Jane")
root = get_root(doc)
social.V().hasLabel('token', 'token_data').drop().iterate()

g = social


def to_graph(token):
    vertex = make_token(
        pos=token.pos_,
        lemma=token.lemma_,
        text=token.orth_,
        dep=token.dep_,
        text_phrase=''.join(child.text_with_ws for child in token.get_subtree).strip()
    )

    token_data = make_vector(token)
    make_dep(vertex, 'data', token_data)

    children_lat = chain(
        (['left', child] for child in token.lefts),
        (['right', child] for child in token.rights),
    )

    for lat, child in children_lat:
        vertex_child = to_graph(child)
        dep = make_dep(vertex, 'dep', vertex_child, lat=lat)

    return vertex


root_vertex = to_graph(root)


def get_child(dep=None, lemma=None, root=False, store=None):
    if root:
        child = social.V().hasLabel('token')
    else:
        child = __.out('dep')

    if dep:
        child = child.has('dep', dep)
    if lemma:
        child = child.has('lemma', lemma)

    if store:
        child = child.aggregate(store)

    return child


def build_trav(token, root=True):
    var_name = 'root' if root else f'v{token.i}'
    parent_trav = get_child(
        lemma=token.lemma_, root=root, store=var_name,
        dep=None if root else token.dep_
    )

    child_travs = [
        build_trav(child, root=False)
        for child in token.children
    ]

    vector_trav = __.out('data').aggregate(f'{var_name}.vector')
    # .aggregate(f'{var_name}.vector')

    vector_trav = __.and_(
        __.out('data').hasLabel('token_data'),
        # __.repeat(x.out('dep')).out('data')
    ).aggregate(f'{var_name}.vector')

    vector_trav = __.coalesce(
        __.repeat(__.out()).until(__.hasLabel("token_data")),
        __.identity().out().hasLabel('token_data')
    ).valueMap().fold().aggregate(f'{var_name}.vector')
    child_travs.append(vector_trav)
    # .values('vector')

    if root:
        pass
        # parent_trav = parent_trav.and_(vector_trav).select(f'{var_name}.vector')
        # print(parent_trav.toList())

    if child_travs:
        parent_trav = parent_trav.and_(*child_travs)

    # print(parent_trav.valueMap().next())
    # parent_trav.select('v1').toList()

    return parent_trav


search_term = get_search_term('Peter loves Jane')
trav = build_trav(search_term)
var_names = [f'v{child.i}' for child in search_term.get_subtree if child.dep_ != 'ROOT'] + ['root']
var_names += [f'v{child.i}.vector' for child in search_term.get_subtree if child.dep_ != 'ROOT'] + ['root.vector']

results = trav.select(*var_names).toList()

# trav.select('root','root.vector').toList()

for result in results:
    for k, v in result.items():
        print(k, g.V(v).valueMap().toList() if type(v[0]) is Vertex else v)

pass


# result = social.V().hasLabel('token').has('lemma', search_term.lemma_).store('v').and_(
#     get_child('nsubj', 'peter').store('s'),
#     get_child().store('o'),
# ).select(*'svo').toList()
#     .and_(
#     __.out('dep').has('dep', 'nsubj').has('lemma', 'peter').store('s'),
#     __.out('dep').has('dep', 'dobj').has('lemma', 'jane').store('o'),
# )

def list_info(trav):
    for result in trav.toList():
        if type(result) is dict:
            for k, v in result.items():
                print(type(v), k, g.V(v).valueMap().toList() if type(v[0]) is Vertex else v)
        elif type(result) is list:
            print(result)
        else:
            print(g.V(result).valueMap().toList())


list_info(
    g.V().hasLabel('token').has('lemma', 'love').out()
    # get_child(lemma='love',root=True).out('data')
)

results = g.V().hasLabel('token').has('lemma', 'peter').coalesce(
    __.repeat(__.out()).until(__.hasLabel("token_data")),
    __.identity().out().hasLabel('token_data')
).values('vector').fold().aggregate('vecs').select('vecs').toList()

children = [
    __.has('lemma', 'peter'),
    __.has('lemma', 'jane').out('dep').has('lemma', 'thin'),
]

children_var = [child.aggregate(f'v{n}') for n, child in enumerate(children)]

not_children = __.out('dep').where(
    __.not_(
        __.or_(
            *children
        )
    )
)

results = g.V().hasLabel('token').has('lemma', 'love').union(
    __.union(
        __.identity(),
        __.repeat(not_children).emit().dedup()
    ).out('data').valueMap().fold().aggregate('root.vector'),
    __.and_(
        __.out('dep').has('lemma', 'peter'),
        __.out('dep').has('lemma', 'jane')
    ).union(
        __.identity(),
        __.out('dep').has('lemma', 'peter').sideEffect(__.valueMap().aggregate('v0')),
        __.out('dep').has('lemma', 'jane').sideEffect(__.valueMap().aggregate('v1'))
    ).valueMap().fold().select('root.vector', 'v0', 'v1')
).toList()


def build_and_children(token):
    query = __.out('dep').has('lemma', token.lemma_)
    child_queries = [build_and_children(child) for child in token.children]
    if child_queries:
        query._and(*child_queries).union(
            child_query.sideEffect(__.valueMap().aggregate(f'v0')) for child_query in child_queries)
    return query


def build_query(token, root=True, add_variables=True):

    if root:
        stem = g.V().hasLabel('token')
    else:
        stem = __.out('dep')

    vector_union = __.union(
        __.identity(),
        __.repeat().emit().dedup() if children else __.union()
    ).out('data').valueMap().fold()

    vector_union= __.union()
    token_union = __.union()

    if add_variables:
        vector_union.aggregate(f'v{token.i}.vector')
        token_union = (__.and_(*children) if children else __.identity()).union(
            __.identity()
        ).valueMap().fold()

    query = stem.has('lemma', token.lemma_).union(
        vector_union,
        token_union
    )
    return query


search_term = get_search_term('Peter loves Jane')
print(build_query(search_term).toList())
print(build_query(search_term,add_variables=False).toList())
print(build_and_children(search_term))
