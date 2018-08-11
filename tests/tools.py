import pandas as pd
from pathlib import Path
from itertools import zip_longest
from graph import g
from tests.config import ACCEPT_RESULTS
from tools import to_python

TEST_DIR=Path(__file__).resolve().parent
RESULTS_DIR = TEST_DIR / 'results'
QUERIES_DIR = TEST_DIR / 'queries'

QUERY_HEADER="""
from graph import g
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order

{query}
"""

def compare_results(obj_query, request, msg=None):
    results = obj_query.get_results_vms(g)
    results = [
        {k:
             f'{v.get("orth")}_({v.get("index_w")}:{v.get("start")},{v.get("end")})' if v else None
         for k, v in result.items()
         }
        for result in results
    ]

    path_query = (QUERIES_DIR / request.node.name).with_suffix('.py')
    query_text_actual=QUERY_HEADER.format(query=to_python(obj_query.get_query(g)))

    path_results = (RESULTS_DIR / request.node.name).with_suffix('.csv')


    if results:
        results = pd.DataFrame(results)
        results = results[sorted(list([c.var for c in obj_query.subtree]))]
        results = results.sort_values(by=list(results.columns))

        csv_text_actual = results.to_csv(encoding='UTF8', index=False)
        # actual=pd.DataFrame(StringIO(csv_text_actual),index_col=False)
    else:
        csv_text_actual = ''

    if ACCEPT_RESULTS or not path_results.exists():
        path_results.write_text(csv_text_actual, encoding='UTF8')

    if ACCEPT_RESULTS or not path_query.exists():
        path_query.write_text(query_text_actual, encoding='UTF8')

    query_text_expected = path_query.read_text(encoding='UTF8')
    assert query_text_expected==query_text_actual

    csv_text_expected = path_results.read_text(encoding='UTF8')

    if not csv_text_expected == csv_text_actual:
        for l1,l2 in zip_longest(csv_text_expected.splitlines(),csv_text_actual.splitlines()):
            print(f'{l1} ||| {l2}')

    assert csv_text_expected == csv_text_actual, [csv_text_expected, csv_text_actual]


