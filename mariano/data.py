from collections import OrderedDict
from pathlib import Path
import attr
import pandas as pd
import re

@attr.s
class DataSource(object):
    base_path = attr.ib(convert=Path)
    encoding = attr.ib(default='utf-8')


@attr.s
class DataSourceMC(DataSource):
    PATTERN_PARA = re.compile(r'(?:\\newline|\\tab|\n)+'),'\n'
    SPACE_PARA = re.compile(r'\s+'),' '

    COLUMNS = ['id', 'description', 'story',
               'q1', 'a11', 'a12', 'a13', 'a14',
               'q2', 'a21', 'a22', 'a23', 'a24',
               'q3', 'a31', 'a32', 'a33', 'a34',
               'q4', 'a41', 'a42', 'a43', 'a44']

    def preprocess_text(self, text):

        for rx,replacement in self.PATTERN_PARA, self.SPACE_PARA:
            text = rx.sub(replacement, text)

        return text

    @staticmethod
    def preprocess_line(line):
        pass

    def get_texts(self):

        df=self.import_data()
        df['texts']=df.story.apply(self.preprocess_text)
        return df.texts

    def import_data(self):

        paths = Path(self.base_path).glob('*.tsv')

        return pd.concat(
            [
                pd.read_csv(path, sep='\t', header=None, names=self.COLUMNS, index_col='id')
                for path in paths
            ],
        )


