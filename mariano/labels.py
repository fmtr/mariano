from enum import StrEnum, auto


class Dep(StrEnum):
    """

    Dependency roles emitted by the English spaCy parser.

    """

    ROOT = 'ROOT'
    ACL = auto()
    ACOMP = auto()
    ADVCL = auto()
    ADVMOD = auto()
    AGENT = auto()
    AMOD = auto()
    APPOS = auto()
    ATTR = auto()
    AUX = auto()
    AUXPASS = auto()
    CASE = auto()
    CC = auto()
    CCOMP = auto()
    COMPOUND = auto()
    CONJ = auto()
    CSUBJ = auto()
    CSUBJPASS = auto()
    DATIVE = auto()
    DEP = auto()
    DET = auto()
    DOBJ = auto()
    EXPL = auto()
    INTJ = auto()
    MARK = auto()
    META = auto()
    NEG = auto()
    NMOD = auto()
    NPADVMOD = auto()
    NSUBJ = auto()
    NSUBJPASS = auto()
    NUMMOD = auto()
    OPRD = auto()
    PARATAXIS = auto()
    PCOMP = auto()
    POBJ = auto()
    POSS = auto()
    PRECONJ = auto()
    PREDET = auto()
    PREP = auto()
    PRT = auto()
    PUNCT = auto()
    QUANTMOD = auto()
    RELCL = auto()
    XCOMP = auto()


class Pos(StrEnum):
    ADJ = 'ADJ'
    ADP = 'ADP'
    ADV = 'ADV'
    AUX = 'AUX'
    CCONJ = 'CCONJ'
    DET = 'DET'
    INTJ = 'INTJ'
    NOUN = 'NOUN'
    NUM = 'NUM'
    PART = 'PART'
    PRON = 'PRON'
    PROPN = 'PROPN'
    PUNCT = 'PUNCT'
    SCONJ = 'SCONJ'
    SPACE = 'SPACE'
    SYM = 'SYM'
    VERB = 'VERB'
    X = 'X'


class Tag(StrEnum):
    DOLLAR = '$'
    CLOSE_QUOTE = "''"
    COMMA = ','
    LRB = '-LRB-'
    RRB = '-RRB-'
    PERIOD = '.'
    COLON = ':'
    ADD = 'ADD'
    AFX = 'AFX'
    CC = 'CC'
    CD = 'CD'
    DT = 'DT'
    EX = 'EX'
    FW = 'FW'
    HYPH = 'HYPH'
    IN = 'IN'
    JJ = 'JJ'
    JJR = 'JJR'
    JJS = 'JJS'
    LS = 'LS'
    MD = 'MD'
    NFP = 'NFP'
    NN = 'NN'
    NNP = 'NNP'
    NNPS = 'NNPS'
    NNS = 'NNS'
    PDT = 'PDT'
    POS = 'POS'
    PRP = 'PRP'
    PRP_POSSESSIVE = 'PRP$'
    RB = 'RB'
    RBR = 'RBR'
    RBS = 'RBS'
    RP = 'RP'
    SYM = 'SYM'
    TO = 'TO'
    UH = 'UH'
    VB = 'VB'
    VBD = 'VBD'
    VBG = 'VBG'
    VBN = 'VBN'
    VBP = 'VBP'
    VBZ = 'VBZ'
    WDT = 'WDT'
    WP = 'WP'
    WP_POSSESSIVE = 'WP$'
    WRB = 'WRB'
    XX = 'XX'
    SPACE = '_SP'
    OPEN_QUOTE = '``'


class Tense(StrEnum):
    PRESENT = auto()
    PAST = auto()


class Side(StrEnum):
    LEFT = auto()
    RIGHT = auto()


class Edge(StrEnum):
    DEPENDENCY = 'dep_'
    SEQ = auto()
    ROOT = auto()
    SENTENCE = auto()
    DENOTES = auto()


class Label(StrEnum):
    TOKEN = 'Token'
    SENTENCE = 'Sentence'
    DOCUMENT = 'Document'
    CONCEPT = 'Concept'


class Take(StrEnum):
    FIRST = auto()
    LAST = auto()
    LONGEST = auto()
    LONGEST_HEAD = auto()
