from mariano.data import DataSourceMC
import en_core_web_lg
import numpy as np

nlp=en_core_web_lg.load()
dsmc=DataSourceMC(r'D:\Downloads\mctest\data\MCTest')

texts=dsmc.get_texts()

docs=[nlp(text) for text in texts]

def get_search_term(string):
    return list(nlp(string).sents)[0].root

search_term=get_search_term('saw')

results=[]
for doc in docs:
    for sent in doc.sents:
        for token in sent.root.get_subtree:
            if token.lemma_==search_term.lemma_:
                results.append(token)


def get_sim(st, v):
    return np.dot(st.vector, v) / (st.vector_norm * np.linalg.norm(v))

def get_sentence(token):
    for sent in token.doc.sents:
        if sent.start <= token.i and sent.end > token.i:
            return sent

skip_tags='PUNCT','DET'
#results_ordered=[]
#for token in results:
#    token_children=[tc for tc in token.subtree if tc.pos_ not in skip_tags]
#    subtree_vectors=[token.vector]+[tc.vector for tc in token_children]
#    subtree_vectors=np.asarray(subtree_vectors)
#    subtree_vector=subtree_vectors.mean(axis=0)
#    sim=get_sim(search_term, subtree_vector)
#    results_ordered.append((sim,token,get_sentence(token),token_children))
#
#for result in sorted(results_ordered,reverse=True):
#    print(result)

def get_root(doc):
    return list(doc.sents)[0].root

def get_mean_vector(token):
    token_children = [tc for tc in token.get_subtree if tc.pos_ not in skip_tags]
    mean_vector=[token.vector]+[tc.vector for tc in token_children]
    mean_vector=np.asarray(mean_vector)
    subtree_vector=mean_vector.mean(axis=0)
    return subtree_vector

def get_subtree_sim(a,b):
    mv_a = get_mean_vector(a)
    mv_b = get_mean_vector(b)
    return np.dot(mv_a, mv_b) / (np.linalg.norm(mv_a) * np.linalg.norm(mv_b))

SYNS={
    'happiness' : {'joy','pleasure','good'}
}

CONCEPTS={
    'emotion': {'happiness','sadness','love', 'anger', 'hate'},
    'cat': ['dog', 'animal']
}
def matches(a,b):
    if not (
            a.lemma_ == b.lemma_ or
            b.lemma_ in SYNS.get(a.lemma_,set()) or
            b.lemma_ in CONCEPTS.get(a.lemma_,set())
    ):
        return False

    if not a.pos_ == b.pos_:
        return False

    if not (a.dep_=='ROOT' or a.dep_==b.dep_):
        return False

    a_negated = len([c for c in a.children if c.dep_ == 'neg']) % 2
    b_negated = len([c for c in b.children if c.dep_ == 'neg']) % 2

    if not a_negated==b_negated:
        return False

    a_children = [tc for tc in a.children if tc.pos_ not in skip_tags]
    b_children = [tc for tc in b.children if tc.pos_ not in skip_tags]

    len_a=len(list(a.get_subtree))
    len_b=len(list(b.get_subtree))

    len_pen=1-(abs(len_a-len_b)/max({len_a,len_b}))
    len_pen=0.5+(len_pen*0.5)

    for sa in a_children:

        if not any(matches(sa,sb) for sb in b_children):
            return False

    return get_subtree_sim(a,b)# * len_pen



# corpus_texts=[
#     'In her fridge she saw meatballs and sauce with shit.',
#     'In her wallet she saw meatballs and sauce with fries and shit.',
# ]
search_term=get_search_term("cat")
scores = []
for doc in docs:


    for sent in doc.sents:

        for token in sent.root.get_subtree:
            score=matches(search_term,token)
            if score:
                scores.append((score, token,' '.join(st.orth_ for st in token.get_subtree), sent, doc))

    scores=sorted(scores,reverse=True)

for score in scores:
    print(score,doc)
pass
rsults_np=np.linspace(1,10000)
import pandas as pd
results_pd=pd.DataFrame(rsults_np)
results_pd.plot()
#''.join(t.string for t in get_root(doc).subtree)
#doc._.hello=True