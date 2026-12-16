from mariano.helpers import *
from mariano.graph import setup_graph

# Brian enjoys fine art, classic cinema, vintage wine and nice food.
# Brian enjoys milk.
# Brian found art in the gallery.
#Brian had nice food within his belly.
    # Although the Internet AS-level topology has been extensively studied over the past few years, little is known about the details of the AS taxonomy.
docs = (
    """

    Brian kept wine in his cellar.
    Brian kept wine in his underground room. 
    """,
)

g = setup_graph(*docs)
# people = union('peter', 'jane')
# love = lemma('love', children=[people])

# conj_nouns = noun(
#     children=[
#         opt(
#             repeat(
#                 noun(dep='conj'), limit=2, children=[noun(dep='conj')]
#             )
#         )
#     ]
# )
in_rel = word(
    dep='prep',
    children=[noun(dep='pobj') @ 'The thing it was in']

) @ "The 'in' relation exactly"
in_rel.output = lambda vm: vm.get('text_len', 0) ** 2

preps = verb(
    children=[
        word(dep='dobj') @ 'The thing',
        in_rel
    ]
) @ "The entire jobby"

preps = union(
    preps,
    lemma('milk') @ "The entire jobby"
)

# q = verb(
#     [
#         -(lemma('art') @ 'art'),
#         lemma('brian') @ 'brian'
#     ]
# )
from mariano.tools import to_python

print(to_python(preps.get_query(g)))

results = preps.get_results_cols(g)

noun_chain = union(

    noun(dep='dobj') @ 'noun_lone',
    noun(
        dep='dobj', children=[
            repeat(word(dep='conj')) @ 'noun_chain',
        ]
    ) @ 'root',

) @ 'union'
noun_chain.output = lambda vm: vm.get('text')


# (verb() /
#  (noun() /
#   (noun() /
#    union(
#        verb(),
#        (noun() / noun())
#    ) /
#    (verb(), noun())
#    )
#   )
#  )
query = verb(
    children=[
        noun(
            dep='dobj',
            children=[
                union(
                    ident(),
                    repeat(word(dep='conj')),
                    children=[opt(word(pos='ADJ') @ 'adjective')]
                ) @ 'noun'
            ]
        )
        # noun_chain
    ]
) @ 'verb'
noun_chain.output = lambda vm: vm.get('text')
query.print(g)

table = query.get_results_cols(g)
print(table)


def conj_chain(token=noun, dep=None, children=None, name=None):
    chain= token(
        dep=dep,
        children=[
            union(
                ident(),
                repeat(token(dep='conj')),
                children=children or []
            ) @ name
        ]
    ) @ 'head_noun'
    return word(children=[chain])

cc_nouns=conj_chain(name='noun') @ 'parent'

query=cc_nouns
query.print(g)
results=query.get_results_cols(g)
print(results)
#
# query=search.Sentence(root=word(),text='test') @ 'sentence'
# query.print(g)
# results=query.get_results_cols(g)
# print(results)
# results


