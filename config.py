
import os
import sys
from pathlib import Path

from platformdirs import user_config_dir, user_data_dir

# Keep Hugging Face output quiet.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

APP_NAME = "PresentationMaker"

# --------------------------------------------------
# APPLICATION RESOURCE DIRECTORY
# --------------------------------------------------

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent

# --------------------------------------------------
# USER DATA DIRECTORY
# --------------------------------------------------

USER_DATA_DIR = Path(
    user_data_dir(APP_NAME, appauthor=False)
)

USER_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# --------------------------------------------------
# USER CONFIGURATION DIRECTORY
# --------------------------------------------------

USER_CONFIG_DIR = Path(
    user_config_dir(APP_NAME, appauthor=False)
)

USER_CONFIG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

if getattr(sys, "frozen", False):
    # Installed application:
    # Read configuration from the user's config directory.
    ENV_FILE = USER_CONFIG_DIR / ".env"
else:
    # Development:
    # Continue using the project's local .env file.
    ENV_FILE = BASE_DIR / ".env"

# --------------------------------------------------
# MODEL CACHE DIRECTORY
# --------------------------------------------------

MODEL_CACHE_DIR = USER_DATA_DIR / "models"

MODEL_CACHE_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# --------------------------------------------------
# WORKSPACE CONFIGURATION
# --------------------------------------------------

WORKSPACE_DIR = Path(
    os.environ.get(
        "PRESENTATIONMAKER_WORKSPACE",
        BASE_DIR
    )
).resolve()

INPUT_DIR = WORKSPACE_DIR / "input_ppts"
OUTPUT_DIR = WORKSPACE_DIR / "output"

DATA_DIR = BASE_DIR / "data"

# --------------------------------------------------
# KNOWLEDGE BASE FILES
# --------------------------------------------------

RECORDS_FILE = OUTPUT_DIR / "slide_records.json"
EMBEDDINGS_FILE = OUTPUT_DIR / "slide_embeddings.npy"
BGE_EMBEDDINGS_FILE = OUTPUT_DIR / "slide_embeddings_bge.npy"

EVALUATION_FILE = DATA_DIR / "evaluation_queries.json"

# --------------------------------------------------
# EMBEDDING CONFIGURATION
# --------------------------------------------------

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384
MAX_SEQ_LENGTH = 256

# --------------------------------------------------
# GEMINI CONFIGURATION
# --------------------------------------------------

GEMINI_MODEL = "gemini-3.1-flash-lite"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)
