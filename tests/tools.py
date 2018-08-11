import pandas as pd
from pathlib import Path

from graph import g
from tests.config import ACCEPT_RESULTS

RESULTS_DIR = Path(__file__).parent / 'results'


def check_results(obj_query, request, msg=None):
    results = obj_query.get_results_vms(g)
    results = [
        {k:
             f'{v.get("orth")}_({v.get("index_w")}:{v.get("start")},{v.get("end")})'
         for k, v in result.items()
         }
        for result in results
    ]

    path = (RESULTS_DIR / request.node.name).with_suffix('.csv')

    if results:
        results = pd.DataFrame(results)
        results=results[sorted(list(results.columns))]
        results = results.sort_values(by=list(results.columns))

        csv_text_actual = results.to_csv(encoding='UTF8', index=False)
        # actual=pd.DataFrame(StringIO(csv_text_actual),index_col=False)
    else:
        csv_text_actual = ''

    if ACCEPT_RESULTS or not path.exists():
        path.write_text(csv_text_actual, encoding='UTF8')

    csv_text_expected = path.read_text(encoding='UTF8')

    assert csv_text_expected == csv_text_actual, csv_text_actual
