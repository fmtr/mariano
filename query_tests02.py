from helpers import *
from graph import setup_graph

docs = (
"""
Brian kept wine in his cellar.
Brian kept wine in his underground room.
Brian keep wine.
Bob keep wine.
Brian kept wine. 
""",
)

g = setup_graph(*docs)

keep=lemma(
    'keep',
    children=[
        lemma('wine') @ 'wine',
        opt(lemma('test') @ 'test'),
        opt(lemma('bob')@ 'bob')
    ]
) @ 'wine_parent'

#verb.output=lambda t: t.get_mismatch_vector(g)#f'{t.pos}_{t.text}'

query=search.Sentence(root=keep) @ 'sent'

#query.output=lambda t: (type(t), t.text)
query=verb() @ 'verb'
results=query.get_results_cols(g)
print(results.to_string())