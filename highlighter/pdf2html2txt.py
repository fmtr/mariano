from pathlib import Path
from lxml import etree
import logging

logging.basicConfig(level=logging.WARNING)

PARSER=etree.HTMLParser()
BASE_PATH=Path('/mnt/scratch/pathology_reports/html')
BASE_PATH_TXT=BASE_PATH/'txt'


def extract_text(path):
    html_str=path.read_text()
    root = etree.fromstring(html_str, parser=PARSER)
    words=[]
    for element in root.iter():
        if element.tag=='div' and element.text and element.text.strip():
            words.append(element.text.strip())
    return ' '.join(words)

def extract_texts():

    if not BASE_PATH_TXT.exists():
        BASE_PATH_TXT.mkdir(exist_ok=True)

    paths = BASE_PATH.glob('*.html')
    for path in sorted(list(paths)):
        path_text=(BASE_PATH_TXT / path.stem).with_suffix('.txt')
        text=extract_text(path)
        path_text.write_text(text)
        logging.info(f'Wrote {path_text}.')
        if len(text)<10:
            logging.warning(f'Little text in {path_text}.')

if __name__=='__main__':
    extract_texts()