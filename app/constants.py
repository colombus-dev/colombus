PROFILE_FILE_EXTENSION = ".json"
NOTEBOOK_FILE_EXTENSION = ".ipynb"

REQUEST_TIMEOUT_SECONDS = 60 * 3
QUERY_TIMEOUT_SECONDS = 30


DEFAULT_STEP = "Other"

__TMP_ENCODING_MAPPING = {
    "Data Collection": "a",
    "Data Preparation": "b",
    "Data Modeling": "c",
    "Model Deployment": "g",
    "Model Evaluation": "h",
    "Save Results": "l",
    DEFAULT_STEP: "o",
}

STEPS = list(__TMP_ENCODING_MAPPING.keys())
