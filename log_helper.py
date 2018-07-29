import logging
from time import strftime
from pathlib import Path

if not Path('logs').is_dir():
    Path('logs').mkdir(exist_ok=True)

logger = logging.getLogger()
log_formatter = logging.Formatter("%(asctime)s:%(name)s.%(levelname)s: %(message)s - %(funcName)s - line %(lineno)d")

file_handler = logging.FileHandler(strftime(r"logs\log_%Y-%m-%d_%H_%M_%S.txt"))
file_handler.setFormatter(log_formatter)
log_handler = logging.StreamHandler()
log_handler.setFormatter(log_formatter)
log_handler.setLevel(logging.DEBUG)
logger.addHandler(log_handler)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)
info = logger.info
