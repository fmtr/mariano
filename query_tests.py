from helpers import *
from graph import setup_graph

docs = (
    """
    Brian enjoys art, cinema, wine and nice food.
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

# preps = verb(
#     children=[
#         lemma('art', pos='NOUN'),
#         alt(
#             word(
#                 dep='prep',
#                 children=[noun(dep='pobj')]
#             ),
#             neg(
#                 word(
#                     dep='prep',
#                     children=[noun(dep='pobj')]
#                 ),
#             )
#         )
#     ]
# )

q=verb(
    [
        -(lemma('art') @ 'art'),
        lemma('brian') @ 'brian'
    ]
)
from tools import to_python
print(to_python(q.get_query(g)))

results = q.get_results_cols(g)
