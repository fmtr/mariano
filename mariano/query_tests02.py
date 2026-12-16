from corio import Path
from mariano.helpers import *
from mariano.graph import setup_graph
import timeit

# docs = (
#     (
#         """
# Genocide is the most serious charge that can be made against a government and is rarely proposed by UN investigators.
# That this report finds sufficient evidence to warrant investigation and prosecution of the senior commanders in the Myanmar armed forces is a searing indictment which will be impossible for members of the international community to ignore.
# However taking Myanmar to the ICC, as recommended by the report, is difficult. It is not a signatory to the Rome Statute that established the court, so a referral to the ICC would need the backing of the permanent five Security Council members - and China is unlikely to agree.
# The report suggests, instead, the establishment of a special independent body by the UN, as happened with Syria, to conduct an investigation in support of war crimes and genocide prosecutions.
# The government of Myanmar has until now rejected numerous investigations alleging massive atrocities by its military. This one will be much harder to dismiss.
# """,
#     )
#     * 25
# )
docs = Path(__file__).with_name('test_docs.txt').read_text().splitlines()
g = setup_graph(*docs)

keep = (
    lemma(
        "keep",
        children=[
            lemma("wine") @ "wine",
            opt(lemma("test") @ "test"),
            opt(lemma("bob") @ "bob"),
        ],
    )
    @ "wine_parent"
)

start = timeit.default_timer()
relation = (
    lemma(
        # 'against',
        # tense='past',
        # pos='VERB',
        children=[
            repeat(word(), limit=100, children=[lemma("government") @ "gov"]),
            # lemma('government') @ 'gov'
            # noun(dep='nsubj') @ 'noun1',
            # lemma('investigation',dep='dobj',) @ 'noun2',
            # opt(word(dep='aux') @ 'aux')
        ]
    )
    @ "verb"
)
# verb.output=lambda t: t.get_mismatch_vector(g)#f'{t.pos}_{t.text}'

query = (
    #search.Sentence(
    #    root=\
    union('come','take','love',children=[lemma('sammie')@'sammie'])@'verb'
    #)
    #@ "sent"
)
# query=relation

# query.output=lambda t: (type(t), t.text)
#
# query=verb() @ 'verb'
#query=search.Sentence() @ 'sent'
results = query.get_results_cols(g)
print(results.to_string())
end = timeit.default_timer()
print(end - start)
#len(query.get_results(g))
#query.print(g)
