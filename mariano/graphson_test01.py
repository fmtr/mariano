import numpy as np
from mariano import search
from mariano.graph import nlp
search.Token.from_text('This is a test.',nlp=nlp)
#nlp.vocab.vectors.most_similar(np.asarray([nlp.vocab['cure'].vector]))

def most_similar(word):
    word=nlp.vocab[word]
    queries = [w for w in word.vocab if w.is_lower == word.is_lower and w.prob >= -15]
    by_similarity = sorted(queries, key=lambda w: word.similarity(w), reverse=True)
    return by_similarity[:100]

for result in most_similar('disease'):
    print(result.lower_)
nlp
