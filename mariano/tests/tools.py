import numpy as np
import pandas as pd
from pathlib import Path
from itertools import zip_longest
from gremlin_python.process.anonymous_traversal import traversal
from mariano.tests.config import ACCEPT_RESULTS, ACCEPT_QUERY, ACCEPT_ALL
from mariano.tools import to_python
from pytest import mark

query_source = traversal().with_(None)

TEST_DIR = Path(__file__).resolve().parent
RESULTS_DIR = TEST_DIR / 'results'
QUERIES_DIR = TEST_DIR / 'queries'

QUERY_HEADER = """
from mariano.graph import setup_graph
from gremlin_python.process.graph_traversal import __ as x
from gremlin_python.process.traversal import P, Pop, Scope, Order
g = setup_graph()

{query}
"""


def param_query(tr):
    return mark.parametrize('func',[compare_query, compare_results])(tr)

def results_to_df(results, obj_query):
    results = [
        {k:
             f'{v.get("text")}_({v.get("index_word")}:{v.get("start")},{v.get("end")})' if v else np.nan
         for k, v in result.items()
         }
        for result in results
    ]

    if results:
        results_df = pd.DataFrame(results)
        #print(results_df.to_string())
        columns=[c.var for c in obj_query.subtree]
        results_df = results_df[columns]
        results_df = results_df.sort_values(by=list(results_df.columns))

        # df = results_df.to_csv(encoding='UTF8', index=False)
        # actual=pd.DataFrame(StringIO(csv_text_actual),index_col=False)
    else:
        results_df = None

    return results_df


def compare_query(obj_query, request, msg=None):
    # Query
    path_query = (QUERIES_DIR / request.node.name).with_suffix('.py')
    query_text_actual = QUERY_HEADER.format(query=to_python(obj_query.get_query(query_source)))
    if ACCEPT_QUERY or ACCEPT_ALL or not path_query.exists():
        path_query.write_text(query_text_actual, encoding='UTF8')

    query_text_expected = path_query.read_text(encoding='UTF8')
    assert query_text_expected == query_text_actual

def compare_results(obj_query, request, msg=None):
    # Results
    g = request.getfixturevalue('graph')
    results_actual = obj_query.get_results_vms(g)
    results_actual = results_to_df(results_actual, obj_query)
    path_results = (RESULTS_DIR / request.node.name).with_suffix('.csv')

    if ACCEPT_RESULTS or ACCEPT_ALL or not path_results.exists():
        if results_actual is not None:
            results_actual.to_csv(path_results, encoding='utf8', index=False)
        else:
            path_results.write_text('')

    if not path_results.read_text():
        results_expected = None
    else:
        results_expected = pd.read_csv(path_results, index_col=False)

    if results_expected is None:
        assert results_actual is None
    else:
        assert results_actual is not None
        pd.testing.assert_frame_equal(results_expected, results_actual.reset_index(drop=True))

def compare_dicts(actual, expected):
    for key in actual.keys() | expected.keys():
        assert key in actual, f'Key "{key}" missing from actual'
        assert key in expected, f'Key "{key}" missing from expected'
        assert actual[key] == expected[key], f'Key "{key}" not equal'

