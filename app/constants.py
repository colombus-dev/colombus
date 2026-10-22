import os
from pathlib import Path

notebooks_storage_path = Path("./data/notebooks")

PARSER_API_URL_PREFIX = os.environ["VESPUCCI_PARSER_API_URL_PREFIX"]

PROFILE_FILE_EXTENSION = ".json"
NOTEBOOK_FILE_EXTENSION = ".ipynb"

REQUEST_TIMEOUT_SECONDS = 60 * 3
QUERY_TIMEOUT_SECONDS = 30


__TMP_ENCODING_MAPPING = {
    "Data Collection": "a",
    "Data Preparation": "b",
    "Data Modeling": "c",
    "Model Deployment": "g",
    "Model Evaluation": "h",
    "Save Results": "l",
}
