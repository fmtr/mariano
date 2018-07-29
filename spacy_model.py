from spacy.cli.download import download

from skim_test_classifier_eb.log_helper import info


def load_model():
    try:
        import en_core_web_sm
    except ModuleNotFoundError:
        info(f'SpaCy model not installed. Installing...')
        download(None, 'en_core_web_sm')
        import en_core_web_sm
    return en_core_web_sm.load()
