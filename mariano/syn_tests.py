from mariano import search
from mariano.graph import nlp, setup_graph

g = setup_graph()
thes=dict(
    pt='cellar',
    pos='NOUN',
    syns=['basement','underground room', 'cellar']
)

syn_set=search.SynonymSet(name='cellar')
syn_set_vertex=syn_set.make_token(g,name=syn_set.name)
syn_queries=[search.Synonym.from_text(syn,nlp) for syn in thes['syns']]

for sq in syn_queries:
    sq.to_graph(g)
    search.make_dep(g, syn_set_vertex, 'syn', sq.vertex)
cellar_query=search.Union(contents=syn_queries)
query=cellar_query.get_query(g)
#s0token=search.Synonym.from_text(syn0,nlp)
cellar_query.get_query(g).toList()
cellar_query_matches=[m[cellar_query.var] for m in cellar_query.get_query(g).toList()]
for cqm in cellar_query_matches:
    search.make_dep(g, cqm, 'syn', syn_set_vertex)
cellar_query