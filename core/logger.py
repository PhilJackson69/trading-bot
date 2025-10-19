import logging
import os

os.makedirs("logs", exist_ok=True)

logger = logging.getLogger("core.trader")
logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler("logs/trading.log")
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(file_handler)
