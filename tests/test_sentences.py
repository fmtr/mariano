import search

from tests.tools import param_query
from tests.fixtures import *


@param_query
def test_sentence_basic(request, func):
    query = search.Sentence()
    func(query, request)
