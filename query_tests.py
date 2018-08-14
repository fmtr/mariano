from helpers import *
from graph import setup_graph

docs = (
    """
    Brian enjoys fine art, classic cinema, vintage wine and nice food.
    Brian enjoys milk.
    Brian found art in the gallery.
    Brian kept wine in his cellar.
    Brian had nice food within his belly.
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
in_rel.output = lambda vm: vm.get('orth_len', 0) ** 2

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
from tools import to_python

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
noun_chain.output = lambda vm: vm.get('orth')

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
noun_chain.output = lambda vm: vm.get('orth')
query.print(g)

table = query.get_results_cols(g)
print(table)
