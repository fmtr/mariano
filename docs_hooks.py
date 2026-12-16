"""

Render GitHub notes and regression results in the Material documentation.

"""

import csv
import re

from corio import Path


RESULTS = Path('mariano/tests/results')


def result_table(match: re.Match) -> str:
    indent, test, columns = match.groups()
    fields = [column.split('=', 1) for column in columns.split('|')]
    headers = [title for title, key in fields]
    rows = [headers, ['---'] * len(fields)]
    source = RESULTS / f'test_{test}[compare_results].csv'
    for record in csv.DictReader(source.read_text().splitlines()):
        rows.append([record[key].rsplit('_(', 1)[0] for title, key in fields])
    prefix = indent + '| '
    return '\n'.join(prefix + ' | '.join(row) + ' |' for row in rows)


def on_page_content(html: str, **kwargs) -> str:
    # Snippets embeds the README after on_page_markdown has run.
    return re.sub(
        r'<blockquote>\s*<p>\[!NOTE\]\s*(.*?)</blockquote>',
        r'<div class="admonition note"><p class="admonition-title">Historical context</p><p>\1</div>',
        html, flags=re.S,
    )


def on_page_markdown(markdown: str, **kwargs) -> str:
    return re.sub(r'^( *)<!-- results (\w+) (.+) -->$', result_table, markdown, flags=re.M)
