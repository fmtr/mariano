from helpers import *
from graph import setup_graph

docs = (
    """
    Brian kept wine in his cellar.
    Brian kept wine in his underground room. 
    """,
)

g = setup_graph(*docs)

query=word(
    children=[lemma('wine') @ 'wine']
) @ 'wine_parent'

query.output=lambda t: (len(t.subtree),len(t.children),type(t))#f'{t.pos}_{t.text}'
results=query.get_results_cols(g)
print(results.to_string())